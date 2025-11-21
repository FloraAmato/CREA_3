import httpx
import logging
from typing import Dict, Any, Optional

from app.core.config import settings

logger = logging.getLogger(__name__)


async def ask_chatbot(
    question: str,
    context: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Send a question to the chatbot API

    Args:
        question: User's question
        context: Optional context (case details, jurisdiction, etc.)

    Returns:
        Chatbot response with answer and similar cases
    """
    payload = {
        "question": question,
        "context": context or {}
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{settings.CHATBOT_API_URL}/api/chat",
                json=payload
            )
            response.raise_for_status()
            result = response.json()

        logger.info("Chatbot query successful")
        return result

    except httpx.HTTPError as e:
        logger.error(f"Error calling chatbot API: {str(e)}")
        return {
            "answer": "I apologize, but I'm currently unable to process your question. The chatbot service is not available. Please try again later or consult a legal professional.",
            "similar_cases": [],
            "error": str(e)
        }
    except Exception as e:
        logger.error(f"Unexpected error in chatbot: {str(e)}")
        return {
            "answer": "An unexpected error occurred. Please try again later.",
            "similar_cases": [],
            "error": str(e)
        }
