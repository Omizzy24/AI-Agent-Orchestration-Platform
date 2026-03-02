"""Unit tests for configuration."""

import os
import pytest
from pydantic import ValidationError as PydanticValidationError

from src.shared.config import Settings


class TestConfig:
    def test_defaults_applied(self):
        s = Settings(google_api_key="k1", tavily_api_key="k2")
        assert s.temporal_address == "localhost:7233"
        assert s.api_port == 8000
        assert s.rate_limit_per_minute == 30

    def test_missing_required_raises(self):
        """Missing required env vars should raise."""
        # Clear env vars that conftest sets
        env_backup = {}
        for key in ["GOOGLE_API_KEY", "TAVILY_API_KEY"]:
            env_backup[key] = os.environ.pop(key, None)
        try:
            with pytest.raises(PydanticValidationError):
                Settings(_env_file=None)
        finally:
            for key, val in env_backup.items():
                if val is not None:
                    os.environ[key] = val

    def test_env_override(self):
        s = Settings(
            google_api_key="k1",
            tavily_api_key="k2",
            api_port=9000,
            log_level="info",
        )
        assert s.api_port == 9000
        assert s.log_level == "info"
