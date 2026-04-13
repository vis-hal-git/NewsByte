from twilio.rest import Client
from app.core.config import settings

def send_whatsapp_digest(user_phone: str, digest_content: str):
    try:
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        message = client.messages.create(
            from_=settings.TWILIO_WHATSAPP_NUMBER,
            body=digest_content,
            to=f"whatsapp:{user_phone}"
        )
        print(f"Message sent to {user_phone}: {message.sid}")
        return True
    except Exception as e:
        print(f"Failed to send message: {e}")
        return False

def format_digest(articles: list) -> str:
    digest = "🧠 *Daily News Digest*\n\n"
    
    for idx, article in enumerate(articles, start=1):
        digest += f"{idx}. *{article['title']}*\n"
        
        summary_bullets = article.get("summary", [])
        if summary_bullets:
            digest += f"👉 Summary: {summary_bullets[0]}\n"
            
        digest += f"📊 Impact: {article.get('impact', 'Medium')}\n"
        digest += f"🔗 {article['url']}\n\n"
        
    return digest
