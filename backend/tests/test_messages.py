def test_list_messages_empty(client, ticket):
    resp = client.get(f"/tickets/{ticket['id']}/messages")
    assert resp.status_code == 200
    assert resp.json() == []


def test_add_message_returns_201(client, ticket):
    resp = client.post(f"/tickets/{ticket['id']}/messages", json={"author": "Sara Chen", "body": "I'm looking into this."})
    assert resp.status_code == 201
    data = resp.json()
    assert data["author"] == "Sara Chen"
    assert data["body"] == "I'm looking into this."
    assert data["ticket_id"] == ticket["id"]
    assert "id" in data
    assert "created_at" in data


def test_messages_returned_in_chronological_order(client, ticket):
    client.post(f"/tickets/{ticket['id']}/messages", json={"author": "customer", "body": "First"})
    client.post(f"/tickets/{ticket['id']}/messages", json={"author": "Sara Chen", "body": "Second"})
    client.post(f"/tickets/{ticket['id']}/messages", json={"author": "customer", "body": "Third"})
    resp = client.get(f"/tickets/{ticket['id']}/messages")
    msgs = resp.json()
    assert len(msgs) == 3
    assert msgs[0]["body"] == "First"
    assert msgs[1]["body"] == "Second"
    assert msgs[2]["body"] == "Third"


def test_message_on_nonexistent_ticket_returns_404(client):
    resp = client.post("/tickets/9999/messages", json={"author": "agent", "body": "test"})
    assert resp.status_code == 404


def test_list_messages_on_nonexistent_ticket_returns_404(client):
    resp = client.get("/tickets/9999/messages")
    assert resp.status_code == 404


def test_messages_isolated_per_ticket(client):
    t1 = client.post("/tickets", json={"subject": "T1", "body": "b", "customer_name": "C", "customer_email": "c@t.com"}).json()
    t2 = client.post("/tickets", json={"subject": "T2", "body": "b", "customer_name": "C", "customer_email": "c@t.com"}).json()
    client.post(f"/tickets/{t1['id']}/messages", json={"author": "agent", "body": "For ticket 1"})
    resp = client.get(f"/tickets/{t2['id']}/messages")
    assert resp.json() == []
