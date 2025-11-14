"""Unit tests for CLI health_check module."""

import asyncio
import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from cli.health_check import (
    format_uptime,
    get_status_color,
    check_health,
)


class TestFormatUptime:
    """Tests for uptime formatting."""

    def test_format_seconds_only(self):
        """Test formatting seconds only."""
        assert format_uptime(45) == "45s"

    def test_format_minutes(self):
        """Test formatting with minutes."""
        assert format_uptime(120) == "2m"

    def test_format_minutes_and_seconds(self):
        """Test formatting with minutes and seconds."""
        assert format_uptime(125) == "2m 5s"

    def test_format_hours(self):
        """Test formatting with hours."""
        assert format_uptime(3600) == "1h"

    def test_format_hours_and_minutes(self):
        """Test formatting with hours and minutes."""
        assert format_uptime(3720) == "1h 2m"

    def test_format_days(self):
        """Test formatting with days."""
        assert format_uptime(86400) == "1d"

    def test_format_complex(self):
        """Test formatting with all units."""
        # 1 day + 2 hours + 3 minutes + 4 seconds
        seconds = 86400 + 7200 + 180 + 4
        assert format_uptime(seconds) == "1d 2h 3m 4s"


class TestGetStatusColor:
    """Tests for status color formatting."""

    def test_healthy_status_color(self):
        """Test healthy status returns green."""
        result = get_status_color("healthy")
        assert "green" in result or result == ""

    def test_degraded_status_color(self):
        """Test degraded status returns yellow."""
        result = get_status_color("degraded")
        assert "yellow" in result or result == ""

    def test_unhealthy_status_color(self):
        """Test unhealthy status returns red."""
        result = get_status_color("unhealthy")
        assert "red" in result or result == ""

    def test_case_insensitive(self):
        """Test color function is case insensitive."""
        assert get_status_color("HEALTHY") == get_status_color("healthy")
        assert get_status_color("Degraded") == get_status_color("degraded")


@pytest.mark.asyncio
class TestCheckHealth:
    """Tests for health check function."""

    async def test_check_health_success(self):
        """Test successful health check."""
        mock_response = {
            "status": "healthy",
            "timestamp": "2025-11-13T12:00:00Z",
            "uptime_seconds": 3600,
            "services": {
                "database": {
                    "status": "healthy",
                    "message": "OK",
                    "response_time_ms": 5,
                }
            },
        }

        with patch("cli.health_check.httpx.AsyncClient") as mock_client:
            mock_instance = AsyncMock()
            mock_instance.get = AsyncMock(
                return_value=MagicMock(
                    status_code=200,
                    json=MagicMock(return_value=mock_response),
                )
            )
            mock_instance.__aenter__.return_value = mock_instance
            mock_client.return_value = mock_instance

            exit_code = await check_health(format_type="json")
            assert exit_code == 0

    async def test_check_health_degraded(self):
        """Test degraded health status."""
        mock_response = {
            "status": "degraded",
            "timestamp": "2025-11-13T12:00:00Z",
            "uptime_seconds": 3600,
            "services": {},
        }

        with patch("cli.health_check.httpx.AsyncClient") as mock_client:
            mock_instance = AsyncMock()
            mock_instance.get = AsyncMock(
                return_value=MagicMock(
                    status_code=200,
                    json=MagicMock(return_value=mock_response),
                )
            )
            mock_instance.__aenter__.return_value = mock_instance
            mock_client.return_value = mock_instance

            exit_code = await check_health(format_type="json")
            assert exit_code == 1

    async def test_check_health_unhealthy(self):
        """Test unhealthy status."""
        mock_response = {
            "status": "unhealthy",
            "timestamp": "2025-11-13T12:00:00Z",
            "uptime_seconds": 3600,
            "services": {},
        }

        with patch("cli.health_check.httpx.AsyncClient") as mock_client:
            mock_instance = AsyncMock()
            mock_instance.get = AsyncMock(
                return_value=MagicMock(
                    status_code=503,
                    json=MagicMock(return_value=mock_response),
                )
            )
            mock_instance.__aenter__.return_value = mock_instance
            mock_client.return_value = mock_instance

            exit_code = await check_health(format_type="json")
            assert exit_code == 2

    async def test_check_health_connection_error(self):
        """Test connection error handling."""
        import httpx

        with patch("cli.health_check.httpx.AsyncClient") as mock_client:
            mock_instance = AsyncMock()
            mock_instance.get = AsyncMock(side_effect=httpx.ConnectError("Connection failed"))
            mock_instance.__aenter__.return_value = mock_instance
            mock_client.return_value = mock_instance

            exit_code = await check_health()
            assert exit_code == 2

    async def test_check_health_timeout(self):
        """Test timeout handling."""
        import httpx

        with patch("cli.health_check.httpx.AsyncClient") as mock_client:
            mock_instance = AsyncMock()
            mock_instance.get = AsyncMock(side_effect=httpx.TimeoutException("Timeout"))
            mock_instance.__aenter__.return_value = mock_instance
            mock_client.return_value = mock_instance

            exit_code = await check_health()
            assert exit_code == 2

    async def test_check_health_json_format(self):
        """Test JSON output format."""
        mock_response = {
            "status": "healthy",
            "timestamp": "2025-11-13T12:00:00Z",
            "uptime_seconds": 3600,
            "services": {},
        }

        with patch("cli.health_check.httpx.AsyncClient") as mock_client, patch(
            "builtins.print"
        ) as mock_print:
            mock_instance = AsyncMock()
            mock_instance.get = AsyncMock(
                return_value=MagicMock(
                    status_code=200,
                    json=MagicMock(return_value=mock_response),
                )
            )
            mock_instance.__aenter__.return_value = mock_instance
            mock_client.return_value = mock_instance

            exit_code = await check_health(format_type="json")
            assert exit_code == 0
            # Should print JSON
            assert mock_print.called


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
