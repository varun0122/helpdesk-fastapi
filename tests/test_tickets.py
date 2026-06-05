def register_user(client, name, email, password):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "name": name,
            "email": email,
            "password": password,
        },
    )
    return response


def login_user(client, email, password):
    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": email,
            "password": password,
        },
    )
    return response


def create_auth_headers(client, name, email, password):
    register_user(client, name, email, password)
    login_response = login_user(client, email, password)
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_create_ticket(client):
    headers = create_auth_headers(
        client,
        name="Varun",
        email="varun@example.com",
        password="secret123",
    )

    payload = {
        "title": "Laptop not starting",
        "description": "My laptop is stuck on boot screen",
        "priority": "high",
    }

    response = client.post("/api/v1/tickets", json=payload, headers=headers)

    assert response.status_code == 201
    data = response.json()

    assert data["title"] == "Laptop not starting"
    assert data["description"] == "My laptop is stuck on boot screen"
    assert data["priority"] == "high"
    assert data["status"] == "open"
    assert "id" in data
    assert "created_by" in data


def test_create_ticket_unauthorized(client):
    payload = {
        "title": "Laptop not starting",
        "description": "My laptop is stuck on boot screen",
        "priority": "high",
    }

    response = client.post("/api/v1/tickets", json=payload)

    assert response.status_code == 403 or response.status_code == 401


def test_list_only_current_users_tickets(client):
    headers_user_1 = create_auth_headers(
        client,
        name="Varun",
        email="varun@example.com",
        password="secret123",
    )

    headers_user_2 = create_auth_headers(
        client,
        name="John",
        email="john@example.com",
        password="secret123",
    )

    client.post(
        "/api/v1/tickets",
        json={
            "title": "User1 Ticket",
            "description": "Issue from user 1",
            "priority": "medium",
        },
        headers=headers_user_1,
    )

    client.post(
        "/api/v1/tickets",
        json={
            "title": "User2 Ticket",
            "description": "Issue from user 2",
            "priority": "low",
        },
        headers=headers_user_2,
    )

    response = client.get("/api/v1/tickets", headers=headers_user_1)

    assert response.status_code == 200
    data = response.json()

    assert len(data) == 1
    assert data[0]["title"] == "User1 Ticket"


def test_get_single_ticket_owner_only(client):
    headers_user_1 = create_auth_headers(
        client,
        name="Varun",
        email="varun@example.com",
        password="secret123",
    )

    headers_user_2 = create_auth_headers(
        client,
        name="John",
        email="john@example.com",
        password="secret123",
    )

    create_response = client.post(
        "/api/v1/tickets",
        json={
            "title": "Private Ticket",
            "description": "This belongs to user 1",
            "priority": "high",
        },
        headers=headers_user_1,
    )

    ticket_id = create_response.json()["id"]

    response = client.get(f"/api/v1/tickets/{ticket_id}", headers=headers_user_2)

    assert response.status_code == 403
    assert response.json()["detail"] == "You are not allowed to access this ticket"


def test_update_ticket_owner_only(client):
    headers_user_1 = create_auth_headers(
        client,
        name="Varun",
        email="varun@example.com",
        password="secret123",
    )

    create_response = client.post(
        "/api/v1/tickets",
        json={
            "title": "Old Title",
            "description": "Old description here",
            "priority": "medium",
        },
        headers=headers_user_1,
    )

    ticket_id = create_response.json()["id"]

    update_response = client.put(
        f"/api/v1/tickets/{ticket_id}",
        json={
            "title": "Updated Title",
            "description": "Updated description here",
            "priority": "critical",
        },
        headers=headers_user_1,
    )

    assert update_response.status_code == 200
    data = update_response.json()

    assert data["title"] == "Updated Title"
    assert data["description"] == "Updated description here"
    assert data["priority"] == "critical"
