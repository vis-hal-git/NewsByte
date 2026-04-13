import json
from openai import AsyncOpenAI
from app.core.config import settings
from app.models.article import Article

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

async def process_article_with_llm(content: str):
    prompt = f"""
    Analyze the following article and extract key information.
    Provide the response strictly as a JSON object with the following schema:
    {{
        "summary": ["bullet point 1", "bullet point 2", "bullet point 3"],
        "importance_score": <float between 1.0 and 10.0 representing global/economic/innovation impact>,
        "impact": "<Low/Medium/High>",
        "classification_topic": "<AI, Finance, Crypto, Startups, Politics, Sports, General, etc.>",
        "entities_extracted": ["entity 1", "entity 2"]
    }}
    
    Article Content:
    {content[:3000]} # Limit to 3000 chars to save tokens
    """
    
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are an intelligent news analyst assistant."},
            {"role": "user", "content": prompt}
        ],
        response_format={ "type": "json_object" }
    )
    
    try:
        result = json.loads(response.choices[0].message.content)
        return dict(
            summary=result.get("summary", []),
            importance_score=float(result.get("importance_score", 0.0)),
            impact=result.get("impact", "Medium"),
            classification_topic=result.get("classification_topic", "General"),
            entities_extracted=result.get("entities_extracted", [])
        )
    except Exception as e:
        print(f"Error parsing LLM response: {e}")
        return None

async def summarize_cluster(articles_content: str):
    prompt = f"""
    Analyze the following articles about the same event.
    Provide the response strictly as a JSON object with the following schema:
    {{
        "unified_summary": ["bullet point 1", "bullet point 2"],
        "conflicting_viewpoints": ["conflict 1", "conflict 2"],
        "final_conclusion": "string conclusion"
    }}
    
    Combined Articles Content:
    {articles_content[:4000]} 
    """
    
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a multi-document synthesis assistant."},
            {"role": "user", "content": prompt}
        ],
        response_format={ "type": "json_object" }
    )
    
    try:
        result = json.loads(response.choices[0].message.content)
        return dict(
            unified_summary=result.get("unified_summary", []),
            conflicting_viewpoints=result.get("conflicting_viewpoints", []),
            final_conclusion=result.get("final_conclusion", "")
        )
    except Exception as e:
        print(f"Error parsing cluster LLM response: {e}")
        return None
