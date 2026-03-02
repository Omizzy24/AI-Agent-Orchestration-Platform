"""E2E tests for the FastAPI API endpoints (no Temporal required)."""

import os
import pytest
from unittest.mock import AsyncMock, MagicMock
from httpx import AsyncClient, ASGITransport


@pytest.fixture
def mock_temporal_client():
    return AsyncMock()


@pytest.fixture
def app(mock_temporal_client):
    from src.api.app import create_app
    from src.api.dependencies import get_temporal_client

    application = create_app()
    application.dependency_overrides[get_temporal_client] = lambda: mock_temporal_client
    return application


@pytest.fixture
async def client(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


class TestHealthEndpoint:
    @pytest.mark.asyncio
    async def test_health_returns_200(self, client):
        resp = await client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "healthy"
        assert data["service"] == "ai-agent-platform"


class TestExecuteEndpoint:
    @pytest.mark.asyncio
    async def test_missing_message_returns_422(self, client):
        resp = await client.post("/api/agent/execute", json={"user_id": "u1"})
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_empty_message_returns_422(self, client):
        resp = await client.post("/api/agent/execute", json={"message": "", "user_id": "u1"})
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_missing_user_id_returns_422(self, client):
        resp = await client.post("/api/agent/execute", json={"message": "Hello"})
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_valid_request_with_mocked_temporal(self, client, mock_temporal_client):
        from src.shared.models import AgentExecutionResponse, WorkflowOutput

        mock_response = AgentExecutionResponse(
            request_id="r1", success=True, message="OK",
            workflow_id="wf-1", execution_time_ms=100,
        )
        mock_output = WorkflowOutput(
            request_id="r1", success=True,
            response=mock_response, execution_time_ms=100,
        )
        mock_temporal_client.execute_workflow = AsyncMock(return_value=mock_output)

        resp = await client.post(
            "/api/agent/execute",
            json={"message": "What is AI?", "user_id": "u1"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"] is True
