import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app



@pytest.mark.asyncio
async def test_create_grant():

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:

        #  SEED FIRST
        await client.post("/seed")

        payload = {
            "document_name": "Q1 Report",
            "grantee_name": "Bob",
            "created_by_name": "Alice",
            "permission": "view",
            "expires_at": "2026-12-31T12:00:00Z"
        }

        response = await client.post("/grants", json=payload)

        print(response.json())

        assert response.status_code == 201