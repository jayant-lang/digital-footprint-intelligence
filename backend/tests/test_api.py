import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from app.core.database import init_db
from app.main import app

@pytest_asyncio.fixture(autouse=True)
async def initialize_test_database():
    await init_db()

@pytest.mark.asyncio
async def test_health_check_endpoint():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        res = await client.get("/api/v1/health")
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "healthy"
        assert "Digital Footprint Intelligence" in data["app_name"]

@pytest.mark.asyncio
async def test_consent_confirmation_enforcement():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Negative Test: Run creation fails without authorization confirmation
        res_fail = await client.post(
            "/api/v1/runs",
            json={
                "target_name": "Unconsented Target",
                "authorization_confirmed": False,
            },
        )
        assert res_fail.status_code == 400
        fail_data = res_fail.json()
        assert fail_data["detail"]["error"]["code"] == "POLICY_DENIED"

        # 2. Positive Test: Run creation succeeds with affirmative consent
        res_success = await client.post(
            "/api/v1/runs",
            json={
                "target_name": "Alexander Vance",
                "authorization_confirmed": True,
                "use_fixture": "alex_vance",
            },
        )
        assert res_success.status_code == 201
        run_data = res_success.json()
        assert run_data["authorization_confirmed"] is True
        assert "id" in run_data
