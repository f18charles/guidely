from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session
import db_models
import models.record as m
from db import get_db

router = APIRouter(prefix="/conversations", tags=["conversations"])

@router.get("", response_model=List[m.ConversationSummary])
async def list_conversations(db: Session = Depends(get_db)):
    pass

@router.get("/{conversation_id}", response_model=m.ConversationDetail)
async def get_conversation(conversation_id: str, db: Session = Depends(get_db)):
    pass

@router.delete("/{conversation_id}")
async def delete_conversation(conversation_id:str, db: Session = Depends(get_db)):
    pass