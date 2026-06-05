import uuid
from datetime import datetime

from app.database import mongo
from app.models.conversation import MessageInput
from app.services.classifier_service import classify_intent
from app.logging_config import get_logger

logger = get_logger(__name__)


async def create_conversation(data: MessageInput) -> dict:
    logger.info("webhook_received", name=data.name, phone=data.phone, message_length=len(data.message))
    
    classification = classify_intent(data.message)
    logger.info("intent_classified", intent=classification["intent"], confidence=classification.get("confidence", 0))

    conversation = {
        "conversation_id": str(uuid.uuid4()),
        "name": data.name,
        "phone": data.phone,
        "message": data.message,
        "timestamp": data.timestamp,
        "intent": classification["intent"],
        "status": "received",
        "suggested_response": generate_response(data.name, classification["intent"]),
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }

    try:
        await mongo.db.conversations.insert_one(conversation)
        logger.info("conversation_saved", conversation_id=conversation["conversation_id"], intent=classification["intent"])
    except Exception as e:
        logger.error("conversation_save_failed", error=str(e), conversation_id=conversation.get("conversation_id"))
        raise

    # Remove o _id do MongoDB antes de devolver a resposta
    conversation.pop("_id", None)

    return conversation


def generate_response(name: str | None, intent: str) -> str:
    if name:
        greeting = f"Olá {name}!"
    else:
        greeting = "Olá!"

    responses = {
        "comercial": f"{greeting} Vou te ajudar com informações comerciais.",
        "suporte": f"{greeting} Entendi seu problema. Vou acionar o time de suporte.",
        "satisfacao": f"{greeting} Que ótimo! Fico feliz em ajudar.",
        "cancelamento": f"{greeting} Lamento que queira cancelar. Vou verificar opções para você.",
        "outro": f"{greeting} Recebi sua mensagem. Em breve te respondo.",
    }

    return responses.get(intent, responses["outro"])


async def get_conversations(skip: int = 0, limit: int = 20) -> list:
    logger.info("fetching_conversations", skip=skip, limit=limit)
    try:
        cursor = mongo.db.conversations.find().skip(skip).limit(limit)
        conversations = await cursor.to_list(length=limit)

        for conversation in conversations:
            conversation.pop("_id", None)

        logger.info("conversations_retrieved", count=len(conversations))
        return conversations
    except Exception as e:
        logger.error("fetch_conversations_failed", error=str(e), skip=skip, limit=limit)
        raise


async def get_conversation_by_id(conversation_id: str) -> dict:
    logger.info("fetching_conversation", conversation_id=conversation_id)
    try:
        conversation = await mongo.db.conversations.find_one(
            {"conversation_id": conversation_id}
        )

        if conversation:
            conversation.pop("_id", None)
            logger.info("conversation_found", conversation_id=conversation_id, intent=conversation.get("intent"))
        else:
            logger.warning("conversation_not_found", conversation_id=conversation_id)

        return conversation
    except Exception as e:
        logger.error("fetch_conversation_failed", error=str(e), conversation_id=conversation_id)
        raise