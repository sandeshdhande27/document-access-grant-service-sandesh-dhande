import pytest


@pytest.mark.asyncio
async def test_create_admin_grant(client):

    payload = {
        "document_name": "Q1 Report",
        "grantee_name": "Bob",
        "created_by_name": "Alice",
        "permission": "admin",
        "expires_at": "2026-12-31T12:00:00Z"
    }

    response = await client.post(
        "/grants",
        json=payload
    )

    assert response.status_code == 201

    data = response.json()

    assert data["permission"] == "admin"