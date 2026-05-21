from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import anthropic
import json
import os
from datetime import datetime

from database import get_db
from models import Ticket
from schemas import SentimentRequest, SentimentResponse, DraftRequest, DraftResponse

router = APIRouter()

VALID_SENTIMENTS = {"positive", "neutral", "negative", "angry"}


def get_claude_client() -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


@router.post("/sentiment", response_model=SentimentResponse)
def analyze_sentiment(data: SentimentRequest, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == data.ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    try:
        client = get_claude_client()
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=256,
            system=(
                "You are a sentiment classifier for customer support tickets.\n"
                "Classify the customer message into exactly one of: positive, neutral, negative, angry.\n"
                "Respond with valid JSON only — no markdown, no explanation outside JSON.\n"
                'Format: {"sentiment": "...", "confidence": 0.XX, "reason": "one sentence"}'
            ),
            messages=[{"role": "user", "content": f"Customer message:\n\n{data.body}"}],
        )
        result = json.loads(response.content[0].text)

        if result.get("sentiment") not in VALID_SENTIMENTS:
            result["sentiment"] = "neutral"

        ticket.sentiment = result["sentiment"]
        ticket.sentiment_reason = result.get("reason")
        ticket.updated_at = datetime.utcnow()
        db.commit()

        return SentimentResponse(**result)
    except anthropic.APIError as e:
        raise HTTPException(status_code=503, detail=f"AI service unavailable: {str(e)}")


@router.post("/draft", response_model=DraftResponse)
def generate_draft(data: DraftRequest, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == data.ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    messages_text = (
        "\n".join(f"{m.author}: {m.body}" for m in ticket.messages)
        if ticket.messages
        else "No previous messages."
    )

    try:
        client = get_claude_client()
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1024,
            system=(
                "You are a professional, empathetic customer support agent.\n"
                "Write a concise reply draft for the support agent to send to the customer.\n"
                "Tone: helpful, clear, and warm. Do not hallucinate solutions you don't know.\n"
                'Respond with valid JSON only. Format: {"draft": "...full reply text..."}'
            ),
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"Ticket subject: {ticket.subject}\n"
                        f"Priority: {ticket.priority}\n"
                        f"Customer: {ticket.customer_name}\n"
                        f"Original message: {ticket.body}\n\n"
                        f"Previous replies:\n{messages_text}\n\n"
                        "Write a reply draft for the support agent."
                    ),
                }
            ],
        )
        result = json.loads(response.content[0].text)
        return DraftResponse(draft=result["draft"])
    except anthropic.APIError as e:
        raise HTTPException(status_code=503, detail=f"AI service unavailable: {str(e)}")
