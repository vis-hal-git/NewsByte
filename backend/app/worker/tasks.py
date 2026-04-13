import asyncio
from app.worker.celery_app import celery_app
from app.services.ingestion import ingest_news
from app.services.llm_service import process_article_with_llm
from app.services.clustering import cluster_articles_and_summarize
from app.services.ranking import rank_articles_for_user
from app.services.delivery import format_digest, send_whatsapp_digest
from app.db.mongodb import db, connect_to_mongo

@celery_app.task
def task_ingest_and_process():
    async def run():
        await connect_to_mongo()
        # 1. Ingest
        new_articles = await ingest_news()
        
        # 2. Extract info with LLM
        if new_articles:
            # We fetch those newly inserted articles by url
            cursor = db.db["articles"].find({"summary": None})
            unprocessed = await cursor.to_list(length=100)
            
            for article in unprocessed:
                llm_data = await process_article_with_llm(article["content"])
                if llm_data:
                    await db.db["articles"].update_one(
                        {"_id": article["_id"]},
                        {"$set": llm_data}
                    )
                    
        # 3. Cluster & Summarize common events
        await cluster_articles_and_summarize()
        
    asyncio.run(run())
    return "Ingestion and processing completed"

@celery_app.task
def task_send_daily_digest():
    async def run():
        await connect_to_mongo()
        
        # Query all registered users
        cursor = db.db["users"].find({})
        users = await cursor.to_list(length=None)
        
        for user in users:
            user_id = user.get("user_id")
            phone_number = user.get("phone_number")
            
            if not user_id or not phone_number:
                continue
                
            ranked_articles = await rank_articles_for_user(user_id=user_id, limit=5)
            
            if ranked_articles:
                digest_content = format_digest(ranked_articles)
                
                # Send to the user's phone
                send_whatsapp_digest(
                    user_phone=phone_number.replace("whatsapp:", ""),
                    digest_content=digest_content
                )
            
    asyncio.run(run())
    return "Digest delivery completed"
