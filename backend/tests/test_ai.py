import json
import pytest
from unittest.mock import patch, MagicMock
import anthropic


def _mock_claude(content: dict):
    mock_resp = MagicMock()
    mock_msg = MagicMock()
    mock_msg.text = json.dumps(content)
    mock_resp.content = [mock_msg]
    return mock_resp


SENTIMENT_PAYLOAD = {"sentiment": "angry", "confidence": 0.95, "reason": "Customer is extremely frustrated about the outage"}
DRAFT_PAYLOAD = {"draft": "Dear Test Customer,\n\nThank you for reaching out. I understand this is urgent and I'm looking into it right now.\n\nBest regards,\nSupport Team"}


# ── Sentiment ─────────────────────────────────────────────────────────────────

def test_sentiment_returns_valid_structure(client, ticket):
    with patch("routers.ai.get_claude_client") as mock_fn:
        mock_fn.return_value.messages.create.return_value = _mock_claude(SENTIMENT_PAYLOAD)
        resp = client.post("/ai/sentiment", json={"ticket_id": ticket["id"], "body": ticket["body"]})
    assert resp.status_code == 200
    data = resp.json()
    assert "sentiment" in data
    assert "confidence" in data
    assert "reason" in data


def test_sentiment_value_is_valid(client, ticket):
    with patch("routers.ai.get_claude_client") as mock_fn:
        mock_fn.return_value.messages.create.return_value = _mock_claude(SENTIMENT_PAYLOAD)
        resp = client.post("/ai/sentiment", json={"ticket_id": ticket["id"], "body": ticket["body"]})
    assert resp.json()["sentiment"] in {"positive", "neutral", "negative", "angry"}


def test_sentiment_saves_to_ticket(client, ticket):
    with patch("routers.ai.get_claude_client") as mock_fn:
        mock_fn.return_value.messages.create.return_value = _mock_claude(SENTIMENT_PAYLOAD)
        client.post("/ai/sentiment", json={"ticket_id": ticket["id"], "body": ticket["body"]})
    updated = client.get(f"/tickets/{ticket['id']}").json()
    assert updated["sentiment"] == "angry"
    assert updated["sentiment_reason"] == SENTIMENT_PAYLOAD["reason"]


def test_sentiment_on_nonexistent_ticket_returns_404(client):
    resp = client.post("/ai/sentiment", json={"ticket_id": 9999, "body": "test message"})
    assert resp.status_code == 404


def test_sentiment_claude_api_error_returns_503(client, ticket):
    with patch("routers.ai.get_claude_client") as mock_fn:
        mock_fn.return_value.messages.create.side_effect = anthropic.APIError(
            "Service unavailable", request=MagicMock(), body=None
        )
        resp = client.post("/ai/sentiment", json={"ticket_id": ticket["id"], "body": "test"})
    assert resp.status_code == 503


def test_sentiment_invalid_value_defaults_to_neutral(client, ticket):
    bad_payload = {"sentiment": "ecstatic", "confidence": 0.8, "reason": "Unknown sentiment"}
    with patch("routers.ai.get_claude_client") as mock_fn:
        mock_fn.return_value.messages.create.return_value = _mock_claude(bad_payload)
        resp = client.post("/ai/sentiment", json={"ticket_id": ticket["id"], "body": "test"})
    assert resp.status_code == 200
    updated = client.get(f"/tickets/{ticket['id']}").json()
    assert updated["sentiment"] == "neutral"


# ── Draft ─────────────────────────────────────────────────────────────────────

def test_draft_returns_non_empty_string(client, ticket):
    with patch("routers.ai.get_claude_client") as mock_fn:
        mock_fn.return_value.messages.create.return_value = _mock_claude(DRAFT_PAYLOAD)
        resp = client.post("/ai/draft", json={"ticket_id": ticket["id"]})
    assert resp.status_code == 200
    assert len(resp.json()["draft"]) > 0


def test_draft_on_nonexistent_ticket_returns_404(client):
    resp = client.post("/ai/draft", json={"ticket_id": 9999})
    assert resp.status_code == 404


def test_draft_claude_api_error_returns_503(client, ticket):
    with patch("routers.ai.get_claude_client") as mock_fn:
        mock_fn.return_value.messages.create.side_effect = anthropic.APIError(
            "Service unavailable", request=MagicMock(), body=None
        )
        resp = client.post("/ai/draft", json={"ticket_id": ticket["id"]})
    assert resp.status_code == 503
