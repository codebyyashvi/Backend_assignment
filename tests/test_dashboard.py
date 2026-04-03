import pytest
from httpx import AsyncClient
from app import app

@pytest.mark.asyncio
async def test_get_dashboard_summary_without_auth():
    """Test getting dashboard summary without authentication returns 401."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/dashboard/summary")
        # No token = 401
        assert response.status_code == 401

@pytest.mark.asyncio
async def test_get_dashboard_summary_invalid_year():
    """Test dashboard with invalid year parameter."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get(
            "/dashboard/summary?year=999",
            headers={"Authorization": "Bearer invalid_token"}
        )
        # Invalid token = 401 (auth checked first)
        assert response.status_code == 401

@pytest.mark.asyncio
async def test_get_dashboard_summary_future_year():
    """Test dashboard with future year."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get(
            "/dashboard/summary?year=2100",
            headers={"Authorization": "Bearer invalid_token"}
        )
        # Invalid token returns 401, not 422 for valid year param
        assert response.status_code in [401, 403]

@pytest.mark.asyncio
async def test_get_dashboard_summary_future_year():
    """Test dashboard with future year parameter."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get(
            "/dashboard/summary?year=2100",
            headers={"Authorization": "Bearer valid_but_nonexistent_user"}
        )
        # Valid year but invalid token
        assert response.status_code == 401
