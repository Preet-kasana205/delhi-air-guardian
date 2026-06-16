from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chatbot import generate_response

router = APIRouter(prefix="/chat", tags=["Chatbot"])


@router.post("/message", response_model=ChatResponse)
def send_message(request: ChatRequest, db: Session = Depends(get_db)):
    return generate_response(db, request.message, request.station_id)