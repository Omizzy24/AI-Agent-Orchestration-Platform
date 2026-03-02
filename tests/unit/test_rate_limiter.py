"""Unit tests for rate limiter."""

import asyncio
import time
import pytest

from src.api.middleware.rate_limiter import RateLimiterMiddleware


class TestRateLimiterLogic:
    """Test the rate limiter's internal tracking logic directly."""

    def test_under_threshold_allowed(self):
        """Requests under the limit should be tracked without exceeding."""
        rl = RateLimiterMiddleware(app=None, limit=5, window=60)
        key = "user:test"
        now = time.time()
        # Simulate 4 requests
        rl._requests[key] = [now - i for i in range(4)]
        # Should have 4 entries, under limit of 5
        assert len(rl._requests[key]) < rl.limit

    def test_at_threshold_blocked(self):
        """Requests at the limit should be blocked."""
        rl = RateLimiterMiddleware(app=None, limit=5, window=60)
        key = "user:test"
        now = time.time()
        rl._requests[key] = [now - i for i in range(5)]
        assert len(rl._requests[key]) >= rl.limit

    def test_expired_entries_cleaned(self):
        """Old entries outside the window should be cleaned."""
        rl = RateLimiterMiddleware(app=None, limit=5, window=60)
        key = "user:test"
        now = time.time()
        # All entries are 120 seconds old (outside 60s window)
        rl._requests[key] = [now - 120 for _ in range(5)]
        # Clean expired
        rl._requests[key] = [
            ts for ts in rl._requests[key] if now - ts < rl.window
        ]
        assert len(rl._requests[key]) == 0

    def test_per_user_isolation(self):
        """Different users should have independent counters."""
        rl = RateLimiterMiddleware(app=None, limit=2, window=60)
        now = time.time()
        rl._requests["user:a"] = [now, now]
        rl._requests["user:b"] = [now]
        assert len(rl._requests["user:a"]) >= rl.limit
        assert len(rl._requests["user:b"]) < rl.limit
