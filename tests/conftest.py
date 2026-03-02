"""Shared test fixtures."""

import os
import pytest

# Set test environment variables before importing settings
os.environ.setdefault("GOOGLE_API_KEY", "test-google-key")
os.environ.setdefault("TAVILY_API_KEY", "test-tavily-key")
os.environ.setdefault("TEMPORAL_ADDRESS", "localhost:7233")


@pytest.fixture
def sample_agent_state():
    """A minimal valid AgentState dict for testing."""
    from src.shared.models import AgentSettings
    return {
        "message": "What is the capital of France?",
        "user_id": "test-user",
        "correlation_id": "test-corr-123",
        "settings": AgentSettings(),
        "validation_result": None,
        "query_type": None,
        "tool_results": [],
        "llm_response": None,
        "guardrail_result": None,
        "final_response": None,
        "nodes_executed": [],
        "error": None,
    }
