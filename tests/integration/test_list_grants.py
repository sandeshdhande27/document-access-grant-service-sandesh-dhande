import pytest


@pytest.mark.asyncio
async def test_list_grants(client):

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

    await client.post("/grants", json=payload)

    # fetch grants
    response = await client.get("/grants")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) > 0

    assert "document_name" in data[0]
    assert "grantee_name" in data[0]