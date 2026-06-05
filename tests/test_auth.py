def test_register_user(client):
    payload = {
        "name": "Varun",
        "email": "varun@example.com",
        "password": "secret123"
    }

    response = client.post("/api/v1/auth/register", json=payload)

    assert response.status_code == 201
    data = response.json()

    assert data["name"] == "Varun"
    assert data["email"] == "varun@example.com"
    assert data["role"] == "employee"
    assert data["is_active"] is True
    assert "id" in data


def test_register_duplicate_email(client):
    payload = {
        "name": "Varun",
        "email": "varun@example.com",
        "password": "secret123"
    }

    client.post("/api/v1/auth/register", json=payload)
    response = client.post("/api/v1/auth/register", json=payload)

    assert response.status_code == 400
    assert response.json()["detail"] == "Email already registered"


def test_login_user(client):
    register_payload = {
        "name": "Varun",
        "email": "varun@example.com",
        "password": "secret123"
    }
    client.post("/api/v1/auth/register", json=register_payload)

    login_payload = {
        "username": "varun@example.com",
        "password": "secret123"
    }

    response = client.post("/api/v1/auth/login", data=login_payload)

    assert response.status_code == 200
    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_password(client):
    register_payload = {
        "name": "Varun",
        "email": "varun@example.com",
        "password": "secret123"
    }
    client.post("/api/v1/auth/register", json=register_payload)

    login_payload = {
        "username": "varun@example.com",
        "password": "wrongpassword"
    }

    response = client.post("/api/v1/auth/login", data=login_payload)

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_get_current_user_me(client):
    register_payload = {
        "name": "Varun",
        "email": "varun@example.com",
        "password": "secret123"
    }
    client.post("/api/v1/auth/register", json=register_payload)

    login_payload = {
        "username": "varun@example.com",
        "password": "secret123"
    }
    login_response = client.post("/api/v1/auth/login", data=login_payload)
    token = login_response.json()["access_token"]

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "varun@example.com"
    assert data["name"] == "Varun"
