from app.db.mongodb import db
from datetime import datetime, timezone
import math

def calculate_recency_score(published_at: datetime) -> float:
    # Ensure published_at is offset-aware and in UTC
    if published_at.tzinfo is None:
        published_at = published_at.replace(tzinfo=timezone.utc)
    
    now = datetime.now(timezone.utc)
    diff_hours = (now - published_at).total_seconds() / 3600
    
    # Recency score decays over 48 hours (max score 10 drops to near 0)
    if diff_hours < 0: 
        diff_hours = 0
    score = 10 * math.exp(-0.05 * diff_hours)
    return max(0, min(10, score))

def calculate_interest_match(article_topic: str, user_topics: list) -> float:
    if article_topic in user_topics:
        return 10.0
    return 2.0

async def rank_articles_for_user(user_id: str, limit: int = 5):
    user = await db.db["users"].find_one({"user_id": user_id})
    if not user:
        return []
    
    user_topics = user.get("topics", [])
    
    # Get recent articles
    cursor = db.db["articles"].find({"summary": {"$ne": None}}).sort("published_at", -1).limit(50)
    articles = await cursor.to_list(length=50)
    
    ranked_articles = []
    
    for article in articles:
        imp_score = article.get("importance_score", 5.0)
        rec_score = calculate_recency_score(article["published_at"])
        topic = article.get("classification_topic", "General")
        int_score = calculate_interest_match(topic, user_topics)
        
        # Ranking Engine formula
        final_score = (imp_score * 0.5) + (int_score * 0.3) + (rec_score * 0.2)
        
        article["final_score"] = final_score
        ranked_articles.append(article)
        
    ranked_articles.sort(key=lambda x: x["final_score"], reverse=True)
    return ranked_articles[:limit]
