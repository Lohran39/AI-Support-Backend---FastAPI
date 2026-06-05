from fastapi import APIRouter, HTTPException
from app.models.conversation import MessageInput
from app.services.conversation_service import create_conversation
router = APIRouter()

@router.post("/messages")
async def receive_message(data: MessageInput):
    try:
        conversation = await create_conversation(data)
        return conversation
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))