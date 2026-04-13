from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class User(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    user_id: str
    topics: List[str] = ["AI", "Finance", "Technology", "Startups"]
    preferred_language: str = "English"
    delivery_time: str = "08:00 AM"
    phone_number: str
    
    class Config:
        populate_by_name = True
