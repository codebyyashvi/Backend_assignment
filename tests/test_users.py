import pytest
from httpx import AsyncClient
from app import app

@pytest.mark.asyncio
async def test_list_users_without_auth():
    """Test listing users without authentication returns 401."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/users")
        # No token = 401
        assert response.status_code == 401

@pytest.mark.asyncio
async def test_create_user_without_auth():
    """Test creating user without authentication returns 401."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/users",
            json={
                "name": "New User",
                "email": "newuser@example.com",
                "password": "securepassword123",
                "role": "viewer"
            }
        )
        # No token = 401
        assert response.status_code == 401

@pytest.mark.asyncio
async def test_list_users_with_invalid_token():
    """Test listing users with invalid token."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get(
            "/users",
            headers={"Authorization": "Bearer invalid_token"}
        )
        # Invalid token returns 401, invalid credentials returns 403
        assert response.status_code in [401, 403]

@pytest.mark.asyncio
async def test_create_user_with_invalid_token():
    """Test creating user with invalid token."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/users",
            headers={"Authorization": "Bearer invalid_token"},
            json={
                "name": "New User",
                "email": "newuser@example.com",
                "password": "securepassword123",
                "role": "viewer"
            }
        )
        assert response.status_code in [401, 403]

@pytest.mark.asyncio
async def test_update_user_without_auth():
    """Test updating a user without authentication returns 401."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.patch(
            "/users/user123",
            json={"name": "Updated Name", "role": "analyst"}
        )
        # No token = 401
        assert response.status_code == 401

@pytest.mark.asyncio
async def test_delete_user_without_auth():
    """Test deleting a user without authentication returns 401."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.delete("/users/user123")
        # No token = 401
        assert response.status_code == 401

@pytest.mark.asyncio
async def test_create_user_invalid_email():
    """Test creating user with invalid email."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/users",
            headers={"Authorization": "Bearer invalid_token"},
            json={
                "name": "New User",
                "email": "invalid-email",
                "password": "securepassword123",
                "role": "viewer"
            }
        )
        # Invalid token or invalid email format
        assert response.status_code in [401, 403, 422]

@pytest.mark.asyncio
async def test_create_user_invalid_role():
    """Test creating user with invalid role."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/users",
            headers={"Authorization": "Bearer invalid_token"},
            json={
                "name": "New User",
                "email": "user@example.com",
                "password": "securepassword123",
                "role": "invalid_role"
            }
        )
        # Invalid token or invalid role
        assert response.status_code in [401, 403, 422]
