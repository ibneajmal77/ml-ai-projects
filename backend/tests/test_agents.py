def test_list_agents_empty(client):
    resp = client.get("/agents")
    assert resp.status_code == 200
    assert resp.json() == []


def test_create_agent_returns_201(client):
    resp = client.post("/agents", json={"name": "Sara Chen", "email": "sara@test.com", "color": "#6366f1"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Sara Chen"
    assert data["email"] == "sara@test.com"
    assert data["color"] == "#6366f1"
    assert "id" in data
    assert "created_at" in data


def test_create_agent_default_color(client):
    resp = client.post("/agents", json={"name": "Bob", "email": "bob@test.com"})
    assert resp.status_code == 201
    assert resp.json()["color"] == "#6366f1"


def test_duplicate_email_returns_409(client):
    client.post("/agents", json={"name": "Agent A", "email": "dup@test.com", "color": "#fff"})
    resp = client.post("/agents", json={"name": "Agent B", "email": "dup@test.com", "color": "#000"})
    assert resp.status_code == 409


def test_list_multiple_agents(client):
    client.post("/agents", json={"name": "Agent 1", "email": "a1@test.com", "color": "#fff"})
    client.post("/agents", json={"name": "Agent 2", "email": "a2@test.com", "color": "#000"})
    resp = client.get("/agents")
    assert resp.status_code == 200
    assert len(resp.json()) == 2
