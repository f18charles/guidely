def test_first_registered_user_becomes_admin(client):
    resp = client.post("/auth/register", json={"username": "alice", "password": "supersecret1"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["user"]["role"] == "admin"
    assert "access_token" in body


def test_second_registered_user_becomes_reader(client):
    client.post("/auth/register", json={"username": "alice", "password": "supersecret1"})
    resp = client.post("/auth/register", json={"username": "bob", "password": "supersecret2"})
    assert resp.status_code == 200
    assert resp.json()["user"]["role"] == "reader"


def test_duplicate_username_registration_rejected(client):
    client.post("/auth/register", json={"username": "alice", "password": "supersecret1"})
    resp = client.post("/auth/register", json={"username": "alice", "password": "different-pw"})
    assert resp.status_code == 409


def test_password_too_short_rejected(client):
    resp = client.post("/auth/register", json={"username": "shorty", "password": "abc"})
    assert resp.status_code == 422


def test_login_with_correct_credentials_succeeds(client):
    client.post("/auth/register", json={"username": "alice", "password": "supersecret1"})
    resp = client.post("/auth/login", json={"username": "alice", "password": "supersecret1"})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_login_with_wrong_password_returns_401(client):
    client.post("/auth/register", json={"username": "alice", "password": "supersecret1"})
    resp = client.post("/auth/login", json={"username": "alice", "password": "wrong-password"})
    assert resp.status_code == 401
    assert set(resp.json().keys()) == {"error", "message", "detail"}


def test_login_with_unknown_username_returns_401(client):
    resp = client.post("/auth/login", json={"username": "nobody", "password": "whatever123"})
    assert resp.status_code == 401


def test_me_with_valid_token_returns_current_user(client, admin_headers):
    resp = client.get("/auth/me", headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["username"] == "admin_user"
    assert resp.json()["role"] == "admin"


def test_me_without_token_returns_401(client):
    resp = client.get("/auth/me")
    assert resp.status_code == 401


def test_me_with_garbage_token_returns_401(client):
    resp = client.get("/auth/me", headers={"Authorization": "Bearer not-a-real-token"})
    assert resp.status_code == 401
