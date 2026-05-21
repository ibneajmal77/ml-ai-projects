from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Message, Ticket
from schemas import MessageCreate, MessageResponse

router = APIRouter()


@router.get("/tickets/{ticket_id}/messages", response_model=list[MessageResponse])
def list_messages(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return (
        db.query(Message)
        .filter(Message.ticket_id == ticket_id)
        .order_by(Message.created_at)
        .all()
    )


@router.post("/tickets/{ticket_id}/messages", response_model=MessageResponse, status_code=201)
def create_message(ticket_id: int, data: MessageCreate, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    msg = Message(ticket_id=ticket_id, **data.model_dump())
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg
