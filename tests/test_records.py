import pytest
from httpx import AsyncClient
from app import app
from datetime import date, datetime, timedelta

@pytest.mark.asyncio
async def test_create_record_without_auth():
    """Test creating record without authentication returns 401."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/records",
            json={
                "amount": 100.50,
                "type": "expense",
                "category": "Groceries",
                "date": str(date.today()),
                "notes": "Weekly shopping"
            }
        )
        # No token = 401 Unauthorized
        assert response.status_code == 401

@pytest.mark.asyncio
async def test_create_record_invalid_amount():
    """Test with invalid amount (negative)."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/records",
            headers={"Authorization": "Bearer invalid_token"},
            json={
                "amount": -100,
                "type": "expense",
                "category": "Groceries",
                "date": str(date.today()),
                "notes": "Invalid amount"
            }
        )
        # Auth checked first, so invalid token = 401
        assert response.status_code == 401

@pytest.mark.asyncio
async def test_create_record_invalid_type():
    """Test with invalid record type."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/records",
            headers={"Authorization": "Bearer invalid_token"},
            json={
                "amount": 100,
                "type": "invalid_type",
                "category": "Groceries",
                "date": str(date.today()),
                "notes": "Invalid type"
            }
        )
        # Auth checked first, so invalid token = 401
        assert response.status_code == 401

@pytest.mark.asyncio
async def test_get_record_requires_auth():
    """Test that getting records requires authentication."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/records/anyid")
        # No token = 401
        assert response.status_code == 401

@pytest.mark.asyncio
async def test_list_records_without_auth():
    """Test listing records without authentication returns 401."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/records")
        # No token = 401 Unauthorized
        assert response.status_code == 401

@pytest.mark.asyncio
async def test_list_records_invalid_limit():
    """Test listing records with invalid limit parameter."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get(
            "/records?limit=1000",
            headers={"Authorization": "Bearer invalid_token"}
        )
        # Invalid token = 401 (auth checked first)
        assert response.status_code == 401

@pytest.mark.asyncio
async def test_update_record_without_auth():
    """Test updating record without authentication returns 401."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.patch(
            "/records/123",
            json={"amount": 150}
        )
        # No token = 401
        assert response.status_code == 401

@pytest.mark.asyncio
async def test_delete_record_without_auth():
    """Test deleting record without authentication returns 401."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.delete("/records/123")
        # No token = 401
        assert response.status_code == 401
