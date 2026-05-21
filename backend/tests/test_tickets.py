def _make_ticket(client, priority="medium", **kwargs):
    payload = {
        "subject": "Test subject",
        "body": "Test body message",
        "customer_name": "Customer",
        "customer_email": "c@test.com",
        "priority": priority,
        **kwargs,
    }
    return client.post("/tickets", json=payload)


# ── Create ────────────────────────────────────────────────────────────────────

def test_create_ticket_returns_201(client):
    resp = _make_ticket(client, priority="high", subject="Payment not working")
    assert resp.status_code == 201
    data = resp.json()
    assert data["subject"] == "Payment not working"
    assert data["status"] == "open"
    assert data["priority"] == "high"
    assert data["sentiment"] is None


def test_create_ticket_missing_subject_returns_422(client):
    resp = client.post("/tickets", json={"body": "body", "customer_name": "C", "customer_email": "c@test.com"})
    assert resp.status_code == 422


def test_create_ticket_invalid_priority_returns_422(client):
    resp = _make_ticket(client, priority="super_urgent")
    assert resp.status_code == 422


# ── List & Filter ─────────────────────────────────────────────────────────────

def test_list_tickets_returns_all(client, ticket):
    resp = client.get("/tickets")
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_filter_by_priority(client):
    _make_ticket(client, priority="critical")
    _make_ticket(client, priority="low")
    resp = client.get("/tickets?priority=critical")
    assert len(resp.json()) == 1
    assert resp.json()[0]["priority"] == "critical"


def test_filter_by_status(client):
    t = _make_ticket(client).json()
    client.patch(f"/tickets/{t['id']}", json={"status": "resolved"})
    _make_ticket(client)  # stays open
    resp = client.get("/tickets?status=resolved")
    assert len(resp.json()) == 1
    assert resp.json()[0]["status"] == "resolved"


def test_filter_by_assigned_agent(client, agent):
    t1 = _make_ticket(client).json()
    _make_ticket(client)  # unassigned
    client.patch(f"/tickets/{t1['id']}", json={"assigned_to": agent["id"]})
    resp = client.get(f"/tickets?assigned_to={agent['id']}")
    assert len(resp.json()) == 1
    assert resp.json()[0]["id"] == t1["id"]


def test_filter_unassigned_tickets(client, agent):
    t1 = _make_ticket(client).json()
    t2 = _make_ticket(client).json()
    client.patch(f"/tickets/{t1['id']}", json={"assigned_to": agent["id"]})
    resp = client.get("/tickets?assigned_to=none")
    ids = [t["id"] for t in resp.json()]
    assert t2["id"] in ids
    assert t1["id"] not in ids


def test_combined_filters(client):
    t1 = _make_ticket(client, priority="high").json()
    _make_ticket(client, priority="high")  # stays open
    client.patch(f"/tickets/{t1['id']}", json={"status": "in_progress"})
    resp = client.get("/tickets?priority=high&status=in_progress")
    assert len(resp.json()) == 1
    assert resp.json()[0]["id"] == t1["id"]


def test_tickets_ordered_newest_first(client):
    t1 = _make_ticket(client, subject="First").json()
    t2 = _make_ticket(client, subject="Second").json()
    resp = client.get("/tickets")
    ids = [t["id"] for t in resp.json()]
    assert ids.index(t2["id"]) < ids.index(t1["id"])


# ── Get ───────────────────────────────────────────────────────────────────────

def test_get_ticket_returns_messages(client, ticket):
    client.post(f"/tickets/{ticket['id']}/messages", json={"author": "Sara", "body": "Hello"})
    resp = client.get(f"/tickets/{ticket['id']}")
    assert resp.status_code == 200
    assert len(resp.json()["messages"]) == 1


def test_get_ticket_not_found(client):
    resp = client.get("/tickets/9999")
    assert resp.status_code == 404


# ── Patch ─────────────────────────────────────────────────────────────────────

def test_patch_ticket_status(client, ticket):
    resp = client.patch(f"/tickets/{ticket['id']}", json={"status": "resolved"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "resolved"


def test_patch_ticket_priority(client, ticket):
    resp = client.patch(f"/tickets/{ticket['id']}", json={"priority": "critical"})
    assert resp.status_code == 200
    assert resp.json()["priority"] == "critical"


def test_patch_invalid_status_returns_422(client, ticket):
    resp = client.patch(f"/tickets/{ticket['id']}", json={"status": "maybe"})
    assert resp.status_code == 422


def test_assign_ticket_to_agent(client, ticket, agent):
    resp = client.patch(f"/tickets/{ticket['id']}", json={"assigned_to": agent["id"]})
    assert resp.status_code == 200
    assert resp.json()["assigned_to"] == agent["id"]
    assert resp.json()["agent"]["name"] == "Test Agent"


def test_assign_ticket_invalid_agent_returns_404(client, ticket):
    resp = client.patch(f"/tickets/{ticket['id']}", json={"assigned_to": 9999})
    assert resp.status_code == 404


def test_patch_nonexistent_ticket_returns_404(client):
    resp = client.patch("/tickets/9999", json={"status": "open"})
    assert resp.status_code == 404


# ── Delete ────────────────────────────────────────────────────────────────────

def test_delete_ticket(client, ticket):
    resp = client.delete(f"/tickets/{ticket['id']}")
    assert resp.status_code == 204
    assert client.get(f"/tickets/{ticket['id']}").status_code == 404


def test_delete_nonexistent_ticket_returns_404(client):
    resp = client.delete("/tickets/9999")
    assert resp.status_code == 404
