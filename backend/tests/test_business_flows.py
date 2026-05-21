"""
End-to-end business flow tests covering the core use cases of the Support Copilot.
"""
import json
from unittest.mock import patch, MagicMock


def _mock_claude(content: dict):
    mock_resp = MagicMock()
    mock_msg = MagicMock()
    mock_msg.text = json.dumps(content)
    mock_resp.content = [mock_msg]
    return mock_resp


def _create_ticket(client, subject="Issue", priority="medium"):
    return client.post("/tickets", json={
        "subject": subject,
        "body": "Customer message body.",
        "customer_name": "Customer",
        "customer_email": "customer@test.com",
        "priority": priority,
    }).json()


def _create_agent(client, name="Agent", email=None):
    email = email or f"{name.lower().replace(' ', '')}@test.com"
    return client.post("/agents", json={"name": name, "email": email, "color": "#6366f1"}).json()


# ── Flow 1: Full ticket lifecycle ─────────────────────────────────────────────

def test_full_ticket_lifecycle(client):
    agent = _create_agent(client, "Sara Chen", "sara@test.com")
    ticket = _create_ticket(client, "Payment issue")

    # 1. Ticket starts as open
    assert ticket["status"] == "open"
    assert ticket["assigned_to"] is None

    # 2. Assign to agent
    resp = client.patch(f"/tickets/{ticket['id']}", json={"assigned_to": agent["id"]})
    assert resp.json()["assigned_to"] == agent["id"]

    # 3. Move to in_progress
    resp = client.patch(f"/tickets/{ticket['id']}", json={"status": "in_progress"})
    assert resp.json()["status"] == "in_progress"

    # 4. Agent sends a reply
    msg = client.post(f"/tickets/{ticket['id']}/messages", json={"author": "Sara Chen", "body": "Working on it now."})
    assert msg.status_code == 201

    # 5. Resolve
    resp = client.patch(f"/tickets/{ticket['id']}", json={"status": "resolved"})
    assert resp.json()["status"] == "resolved"

    # 6. Close
    resp = client.patch(f"/tickets/{ticket['id']}", json={"status": "closed"})
    assert resp.json()["status"] == "closed"


# ── Flow 2: Triage angry tickets ──────────────────────────────────────────────

def test_triage_angry_tickets_via_filter(client):
    tickets = [_create_ticket(client, f"Ticket {i}") for i in range(5)]

    with patch("routers.ai.get_claude_client") as mock_fn:
        # First 3 tickets → angry
        mock_fn.return_value.messages.create.return_value = _mock_claude(
            {"sentiment": "angry", "confidence": 0.92, "reason": "Frustrated customer"}
        )
        for t in tickets[:3]:
            client.post("/ai/sentiment", json={"ticket_id": t["id"], "body": t["body"]})

        # Last 2 tickets → positive
        mock_fn.return_value.messages.create.return_value = _mock_claude(
            {"sentiment": "positive", "confidence": 0.88, "reason": "Happy customer"}
        )
        for t in tickets[3:]:
            client.post("/ai/sentiment", json={"ticket_id": t["id"], "body": t["body"]})

    angry = client.get("/tickets?sentiment=angry").json()
    positive = client.get("/tickets?sentiment=positive").json()

    assert len(angry) == 3
    assert len(positive) == 2
    assert all(t["sentiment"] == "angry" for t in angry)


# ── Flow 3: Supervisor reassignment ──────────────────────────────────────────

def test_supervisor_reassigns_ticket(client):
    agent_a = _create_agent(client, "Agent A", "agent_a@test.com")
    agent_b = _create_agent(client, "Agent B", "agent_b@test.com")
    ticket = _create_ticket(client)

    # Assign to agent A
    client.patch(f"/tickets/{ticket['id']}", json={"assigned_to": agent_a["id"]})
    assert client.get(f"/tickets/{ticket['id']}").json()["assigned_to"] == agent_a["id"]

    # Supervisor reassigns to agent B
    resp = client.patch(f"/tickets/{ticket['id']}", json={"assigned_to": agent_b["id"]})
    assert resp.json()["assigned_to"] == agent_b["id"]
    assert resp.json()["agent"]["name"] == "Agent B"


# ── Flow 4: AI draft → edit → send ───────────────────────────────────────────

def test_ai_draft_then_send_reply(client, ticket):
    draft_text = "Dear Customer, thank you for reaching out. We are investigating your issue."

    with patch("routers.ai.get_claude_client") as mock_fn:
        mock_fn.return_value.messages.create.return_value = _mock_claude({"draft": draft_text})
        draft_resp = client.post("/ai/draft", json={"ticket_id": ticket["id"]})

    assert draft_resp.status_code == 200
    assert draft_resp.json()["draft"] == draft_text

    # Agent sends the draft as a reply
    msg_resp = client.post(f"/tickets/{ticket['id']}/messages", json={"author": "Support Agent", "body": draft_text})
    assert msg_resp.status_code == 201

    # Thread now has the reply
    messages = client.get(f"/tickets/{ticket['id']}/messages").json()
    assert len(messages) == 1
    assert messages[0]["body"] == draft_text
    assert messages[0]["author"] == "Support Agent"


# ── Flow 5: Critical escalation ───────────────────────────────────────────────

def test_critical_ticket_escalation(client):
    ticket = _create_ticket(client, priority="low")
    assert ticket["priority"] == "low"

    # Escalate priority
    resp = client.patch(f"/tickets/{ticket['id']}", json={"priority": "critical"})
    assert resp.json()["priority"] == "critical"

    # Verify persisted
    fetched = client.get(f"/tickets/{ticket['id']}").json()
    assert fetched["priority"] == "critical"


# ── Flow 6: Multi-turn conversation ──────────────────────────────────────────

def test_multi_turn_conversation_order(client, ticket):
    turns = [
        ("customer", "I can't log in. My account seems locked."),
        ("Sara Chen", "Hi! I'm looking into your account now. Can you share your username?"),
        ("customer", "Sure, it's johndoe@example.com"),
        ("Sara Chen", "Found it! Your account was locked due to too many failed attempts. I've unlocked it now."),
        ("customer", "That worked, thank you so much!"),
    ]

    for author, body in turns:
        client.post(f"/tickets/{ticket['id']}/messages", json={"author": author, "body": body})

    messages = client.get(f"/tickets/{ticket['id']}/messages").json()
    assert len(messages) == len(turns)
    for i, (author, body) in enumerate(turns):
        assert messages[i]["author"] == author
        assert messages[i]["body"] == body


# ── Flow 7: Unassigned ticket queue ──────────────────────────────────────────

def test_unassigned_ticket_queue(client):
    agent = _create_agent(client, "Sara", "sara2@test.com")
    t1 = _create_ticket(client, "Assigned ticket")
    t2 = _create_ticket(client, "Unassigned ticket A")
    t3 = _create_ticket(client, "Unassigned ticket B")

    client.patch(f"/tickets/{t1['id']}", json={"assigned_to": agent["id"]})

    unassigned = client.get("/tickets?assigned_to=none").json()
    ids = [t["id"] for t in unassigned]
    assert t1["id"] not in ids
    assert t2["id"] in ids
    assert t3["id"] in ids
