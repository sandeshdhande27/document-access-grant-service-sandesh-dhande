import pytest


@pytest.mark.asyncio
async def test_revoke_grant(client):

    # seed DB
    await client.post("/seed")

    # create grant
    payload = {
        "document_name": "Q1 Report",
        "grantee_name": "Bob",
        "created_by_name": "Alice",
        "permission": "view",
        "expires_at": "2026-12-31T12:00:00Z"
    }

    create_response = await client.post(
        "/grants",
        json=payload
    )

    assert create_response.status_code == 201

    grant_data = create_response.json()

    grant_id = grant_data["grant_id"]

    # revoke grant
    response = await client.delete(
        f"/grants/{grant_id}",
        params={"revoked_by": "Alice"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "Grant revoked successfully"