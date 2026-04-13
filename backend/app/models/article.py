from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List

class ArticleBase(BaseModel):
    title: str
    content: str
    source: str
    url: str
    published_at: datetime
    category: Optional[str] = "General"

class ArticleCreate(ArticleBase):
    pass

class Article(ArticleBase):
    id: Optional[str] = Field(None, alias="_id")
    summary: Optional[List[str]] = None
    importance_score: float = 0.0
    impact: str = "Medium"
    classification_topic: str = "General"
    entities_extracted: List[str] = []
    cluster_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
