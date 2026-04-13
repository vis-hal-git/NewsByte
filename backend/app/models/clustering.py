from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class ClusteredEvent(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    cluster_id: str
    topic: str
    article_ids: List[str]
    unified_summary: List[str]
    conflicting_viewpoints: Optional[List[str]] = None
    final_conclusion: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
