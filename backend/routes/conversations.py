from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session
import db_models
import models.record as m
from db import get_db
from deps.auth_deps import get_current_user

router = APIRouter(prefix="/conversations", tags=["conversations"])

@router.get("", response_model=List[m.ConversationSummary])
async def list_conversations(db: Session = Depends(get_db), _user: db_models.User = Depends(get_current_user)):
    rows = (
        db.query(db_models.Conversation, func.count(db_models.Chat.id).label("message_count"),)
        .outerjoin(db_models.Chat, db_models.Chat.conversation_id == db_models.Conversation.id)
        .filter(db_models.Conversation.user_id == _user.id)
        .group_by(db_models.Conversation.id)
        .order_by(db_models.Conversation.updated_at.desc())
        .all()
    )
    return [
        m.ConversationSummary(
            id = conversation.id,
            title = conversation.title,
            user_id= conversation.user_id,
            updated_at=conversation.updated_at,
            message_count=message_count,
        )
        for conversation, message_count in rows
    ]

@router.get("/{conversation_id}", response_model=m.ConversationDetail)
async def get_conversation(conversation_id: str, db: Session = Depends(get_db), _user: db_models.User = Depends(get_current_user)):
    conversation = (
        db.query(db_models.Conversation)
        .filter(
            db_models.Conversation.id == conversation_id,
            db_models.Conversation.user_id == _user.id,
        )
        .first()
    )
    if conversation is None:
        raise HTTPException(404, "Conversation not found")
    
    chats = (
        db.query(db_models.Chat)
        .filter(db_models.Chat.conversation_id == conversation_id)
        .order_by(db_models.Chat.created_at.asc())
        .all()
    )

    messages = [
        m.ChatMessage(
            id=chat.id,
            type=chat.type,
            content=chat.content,
            sources = [
                m.Source(doc_name=s.doc_name, snippet=s.snippet, score=s.score)
                for s in chat.sources
            ],
            latency_ms=chat.latency_ms,
            created_at=chat.created_at
        )
        for chat in chats
    ]

    return m.ConversationDetail(
        id=conversation_id,
        title=conversation.title,
        created_at=conversation.created_at,
        messages=messages
    )

@router.delete("/{conversation_id}")
async def delete_conversation(conversation_id:str, db: Session = Depends(get_db), _user: db_models.User = Depends(get_current_user)):
    conversation = (
        db.query(db_models.Conversation)
        .filter(
            db_models.Conversation.id == conversation_id,
            db_models.Conversation.user_id == _user.id,
        )
        .first()
    )
    if conversation is None:
        raise HTTPException(404, "conversation not found")
    
    db.delete(conversation)
    db.commit()
    return {"deleted": conversation_id}