def register_user(client, name, email, password):
    return client.post(
        "/api/v1/auth/register",
        json={
            "name": name,
            "email": email,
            "password": password,
        },
    )


def login_user(client, email, password):
    return client.post(
        "/api/v1/auth/login",
        data={
            "username": email,
            "password": password,
        },
    )


def create_auth_headers(client, name, email, password):
    register_user(client, name, email, password)
    login_response = login_user(client, email, password)
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def create_ticket(client, headers, title="Laptop issue", description="Laptop not working", priority="high"):
    return client.post(
        "/api/v1/tickets",
        json={
            "title": title,
            "description": description,
            "priority": priority,
        },
        headers=headers,
    )


def test_add_comment_to_own_ticket(client):
    headers = create_auth_headers(
        client,
        name="Varun",
        email="varun@example.com",
        password="secret123",
    )

    ticket_response = create_ticket(client, headers)
    ticket_id = ticket_response.json()["id"]

    response = client.post(
        f"/api/v1/tickets/{ticket_id}/comments",
        json={"message": "Please resolve this urgently"},
        headers=headers,
    )

    assert response.status_code == 201
    data = response.json()

    assert data["ticket_id"] == ticket_id
    assert data["message"] == "Please resolve this urgently"
    assert "id" in data
    assert "user_id" in data


def test_add_comment_to_other_users_ticket_forbidden(client):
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

    ticket_response = create_ticket(client, headers_user_1)
    ticket_id = ticket_response.json()["id"]

    response = client.post(
        f"/api/v1/tickets/{ticket_id}/comments",
        json={"message": "I should not be allowed"},
        headers=headers_user_2,
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "You are not allowed to comment on this ticket"


def test_list_comments_for_own_ticket(client):
    headers = create_auth_headers(
        client,
        name="Varun",
        email="varun@example.com",
        password="secret123",
    )

    ticket_response = create_ticket(client, headers)
    ticket_id = ticket_response.json()["id"]

    client.post(
        f"/api/v1/tickets/{ticket_id}/comments",
        json={"message": "First comment"},
        headers=headers,
    )

    client.post(
        f"/api/v1/tickets/{ticket_id}/comments",
        json={"message": "Second comment"},
        headers=headers,
    )

    response = client.get(
        f"/api/v1/tickets/{ticket_id}/comments",
        headers=headers,
    )

    assert response.status_code == 200
    data = response.json()

    assert len(data) == 2
    assert data[0]["message"] == "First comment"
    assert data[1]["message"] == "Second comment"


def test_list_comments_for_other_users_ticket_forbidden(client):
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

    ticket_response = create_ticket(client, headers_user_1)
    ticket_id = ticket_response.json()["id"]

    client.post(
        f"/api/v1/tickets/{ticket_id}/comments",
        json={"message": "Ticket owner comment"},
        headers=headers_user_1,
    )

    response = client.get(
        f"/api/v1/tickets/{ticket_id}/comments",
        headers=headers_user_2,
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "You are not allowed to view comments for this ticket"


def test_add_comment_ticket_not_found(client):
    headers = create_auth_headers(
        client,
        name="Varun",
        email="varun@example.com",
        password="secret123",
    )

    response = client.post(
        "/api/v1/tickets/999/comments",
        json={"message": "Comment on non-existing ticket"},
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Ticket not found"