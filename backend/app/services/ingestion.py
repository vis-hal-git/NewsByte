import feedparser
import asyncio
from datetime import datetime
from bs4 import BeautifulSoup
from typing import List
from app.db.mongodb import db
from app.models.article import ArticleCreate

RSS_FEEDS = [
    "https://feeds.bbci.co.uk/news/world/rss.xml",
    "https://techcrunch.com/feed/"
]

def clean_html(raw_html: str) -> str:
    soup = BeautifulSoup(raw_html, "html.parser")
    return soup.get_text(separator=' ', strip=True)

async def fetch_rss_feeds() -> List[ArticleCreate]:
    articles = []
    for url in RSS_FEEDS:
        feed = feedparser.parse(url)
        for entry in feed.entries:
            content = entry.get('content', [{'value': entry.get('summary', '')}])[0]['value']
            cleaned_content = clean_html(content)
            
            # Basic deduplication checking in db
            existing = await db.db["articles"].find_one({"url": entry.link})
            if not existing:
                published = datetime.now()
                if hasattr(entry, 'published_parsed') and entry.published_parsed:
                    published = datetime(*entry.published_parsed[:6])
                
                article = ArticleCreate(
                    title=entry.title,
                    content=cleaned_content,
                    source=url,
                    url=entry.link,
                    published_at=published,
                    category="General"
                )
                articles.append(article)
    return articles

async def ingest_news():
    print("Starting news ingestion...")
    new_articles = await fetch_rss_feeds()
    if new_articles:
        articles_dicts = [a.model_dump() for a in new_articles]
        await db.db["articles"].insert_many(articles_dicts)
        print(f"Ingested {len(new_articles)} new articles.")
    else:
        print("No new articles found.")
    return new_articles
