from sentence_transformers import SentenceTransformer
from sklearn.cluster import DBSCAN
import numpy as np
from app.db.mongodb import db
from app.models.clustering import ClusteredEvent
from app.services.llm_service import summarize_cluster
import uuid

# Load a pre-trained sentence transformer model
# Using a small, fast model
model = SentenceTransformer('all-MiniLM-L6-v2')

async def cluster_articles_and_summarize():
    print("Starting article clustering...")
    cursor = db.db["articles"].find({"cluster_id": None})
    articles = await cursor.to_list(length=100)
    
    if len(articles) < 2:
        print("Not enough unclustered articles.")
        return

    texts = [f"{a['title']} {a['content']}" for a in articles]
    embeddings = model.encode(texts)

    # Use DBSCAN to find dense clusters
    # eps = 0.5 (max distance between two samples), min_samples = 2
    clustering = DBSCAN(eps=0.5, min_samples=2, metric='cosine').fit(embeddings)

    clusters = {}
    for idx, label in enumerate(clustering.labels_):
        if label != -1:  # -1 means noise (unclustered)
            if label not in clusters:
                clusters[label] = []
            clusters[label].append(articles[idx])
            
    # Process each cluster
    for label, cluster_articles in clusters.items():
        cluster_id = str(uuid.uuid4())
        
        # Update articles with cluster_id
        article_ids = []
        combined_content = ""
        for a in cluster_articles:
            article_ids.append(str(a["_id"]))
            combined_content += f"Title: {a['title']}\nContent: {a['content'][:500]}\n---\n"
            await db.db["articles"].update_one(
                {"_id": a["_id"]},
                {"$set": {"cluster_id": cluster_id}}
            )
            
        # Get multi-document summary from LLM
        cluster_data = await summarize_cluster(combined_content)
        if cluster_data:
            event = ClusteredEvent(
                cluster_id=cluster_id,
                topic=cluster_articles[0].get("classification_topic", "General"),
                article_ids=article_ids,
                unified_summary=cluster_data.get("unified_summary", []),
                conflicting_viewpoints=cluster_data.get("conflicting_viewpoints", []),
                final_conclusion=cluster_data.get("final_conclusion", "")
            )
            await db.db["clustered_events"].insert_one(event.model_dump(by_alias=True))
            print(f"Created cluster {cluster_id} with {len(article_ids)} articles.")
