import pytest
from httpx import AsyncClient
from app import app
import uuid

@pytest.mark.asyncio
async def test_register_invalid_email():
    """Test registration with invalid email format returns 422."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/auth/register",
            json={
                "name": "Test User",
                "email": "invalid-email",
                "password": "securepassword123"
            }
        )
        assert response.status_code == 422

@pytest.mark.asyncio
async def test_me_without_token():
    """Test accessing /me endpoint without token returns 401."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/auth/me")
        # No token provided = 401 Unauthorized
        assert response.status_code == 401
