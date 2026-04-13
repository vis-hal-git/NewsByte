from fastapi import APIRouter, HTTPException
from typing import List
from app.db.mongodb import db
from app.services.ranking import rank_articles_for_user

router = APIRouter()

@router.get("/feed/{user_id}", response_model=List[dict])
async def get_personalized_feed(user_id: str):
    """
    Get a personalized feed of news articles.
    """
    articles = await rank_articles_for_user(user_id, limit=20)
    
    # Format for JSON serialization (handling object id and datetime)
    formatted = []
    for a in articles:
        a["_id"] = str(a.get("_id", ""))
        a["published_at"] = a["published_at"].isoformat() if a.get("published_at") else ""
        if "created_at" in a:
            a["created_at"] = a["created_at"].isoformat()
        formatted.append(a)
        
    return formatted

@router.get("/topics", response_model=List[str])
async def get_trending_topics():
    """
    Get current trending topics based on latest clustered events.
    """
    cursor = db.db["clustered_events"].find().sort("created_at", -1).limit(10)
    events = await cursor.to_list(length=10)
    topics = set()
    for e in events:
        topics.add(e.get("topic", "General"))
        
    return list(topics) if topics else ["AI", "Finance", "Technology", "Startups"]

from pydantic import BaseModel

class UserSubscription(BaseModel):
    phone_number: str
    topics: List[str]

@router.post("/subscribe")
async def subscribe_user(sub: UserSubscription):
    """
    Subscribe a user with their phone number and topics.
    """
    result = await db.db["users"].update_one(
        {"user_id": sub.phone_number},
        {"$set": {
            "phone_number": sub.phone_number,
            "topics": sub.topics
        }},
        upsert=True
    )
    return {"message": "Subscribed successfully"}
