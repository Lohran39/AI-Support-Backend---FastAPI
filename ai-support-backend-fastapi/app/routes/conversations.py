from fastapi import APIRouter, HTTPException, Query
from app.services.conversation_service import (
    get_conversations,
    get_conversation_by_id,
)

router = APIRouter()


@router.get("/")
async def list_conversations(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100)
):
    conversations = await get_conversations(skip=skip, limit=limit)
    return {"conversations": conversations, "skip": skip, "limit": limit}


@router.get("/{conversation_id}")
async def get_conversation(conversation_id: str):
    conversation = await get_conversation_by_id(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation