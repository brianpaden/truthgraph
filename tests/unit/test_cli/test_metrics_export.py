"""Unit tests for CLI metrics_export module."""

import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from cli.metrics_export import (
    format_csv,
    format_json,
    export_metrics,
)


class TestFormatJson:
    """Tests for JSON formatting."""

    def test_format_json_pretty(self):
        """Test pretty JSON formatting."""
        data = {"key": "value", "nested": {"a": 1}}
        result = format_json(data, pretty=True)
        parsed = json.loads(result)
        assert parsed == data
        assert "\n" in result  # Pretty printed

    def test_format_json_compact(self):
        """Test compact JSON formatting."""
        data = {"key": "value", "nested": {"a": 1}}
        result = format_json(data, pretty=False)
        parsed = json.loads(result)
        assert parsed == data

    def test_format_json_with_floats(self):
        """Test JSON formatting with float values."""
        data = {"value": 1.234, "percentage": 99.99}
        result = format_json(data)
        parsed = json.loads(result)
        assert parsed["value"] == 1.234


class TestFormatCsv:
    """Tests for CSV formatting."""

    def test_format_csv_basic(self):
        """Test basic CSV formatting."""
        data = {
            "metrics": {
                "api.requests.total": {"value": 100, "timestamp": 123456},
                "api.error.rate": {"value": 0.5, "timestamp": 123456},
            }
        }

        result = format_csv(data)
        lines = result.strip().split("\n")

        # Should have header + 2 metrics
        assert len(lines) >= 2
        assert "metric_name" in lines[0]

    def test_format_csv_with_labels(self):
        """Test CSV formatting with labels."""
        data = {
            "metrics": {
                "container.api.cpu.percent": {
                    "value": 25,
                    "timestamp": 123456,
                    "labels": {"service": "api"},
                }
            }
        }

        result = format_csv(data)
        lines = result.strip().split("\n")

        assert len(lines) >= 2
        assert "service" in result or "api" in result

    def test_format_csv_empty_metrics(self):
        """Test CSV formatting with no metrics."""
        data = {"metrics": {}}
        result = format_csv(data)

        lines = result.strip().split("\n")
        # Should have header at minimum
        assert len(lines) >= 1


@pytest.mark.asyncio
class TestExportMetrics:
    """Tests for metrics export function."""

    async def test_export_metrics_json(self):
        """Test JSON format export."""
        mock_data = {
            "metrics": {
                "api.requests.total": {"value": 100, "timestamp": 123456}
            }
        }

        with patch("cli.metrics_export.fetch_metrics", new_callable=AsyncMock) as mock_fetch:
            mock_fetch.return_value = mock_data

            output, exit_code = await export_metrics(format_type="json")

            assert exit_code == 0
            assert "api.requests.total" in output

    async def test_export_metrics_prometheus(self):
        """Test Prometheus format export."""
        mock_prometheus = "# HELP api_requests_total Total requests\napi_requests_total 100"

        with patch(
            "cli.metrics_export.fetch_prometheus",
            new_callable=AsyncMock,
        ) as mock_fetch:
            mock_fetch.return_value = mock_prometheus

            output, exit_code = await export_metrics(format_type="prometheus")

            assert exit_code == 0
            assert "api_requests_total" in output

    async def test_export_metrics_csv(self):
        """Test CSV format export."""
        mock_data = {
            "metrics": {
                "api.requests.total": {"value": 100, "timestamp": 123456}
            }
        }

        with patch("cli.metrics_export.fetch_metrics", new_callable=AsyncMock) as mock_fetch:
            mock_fetch.return_value = mock_data

            output, exit_code = await export_metrics(format_type="csv")

            assert exit_code == 0
            assert "metric_name" in output
            assert "api.requests.total" in output

    async def test_export_metrics_connection_error(self):
        """Test connection error handling."""
        import httpx

        with patch("cli.metrics_export.fetch_metrics", new_callable=AsyncMock) as mock_fetch:
            mock_fetch.side_effect = httpx.ConnectError("Connection failed")

            output, exit_code = await export_metrics()

            assert exit_code == 1
            assert "ERROR" in output or "connect" in output.lower()

    async def test_export_metrics_timeout(self):
        """Test timeout handling."""
        import httpx

        with patch("cli.metrics_export.fetch_metrics", new_callable=AsyncMock) as mock_fetch:
            mock_fetch.side_effect = httpx.TimeoutException("Timeout")

            output, exit_code = await export_metrics()

            assert exit_code == 1
            assert "timeout" in output.lower() or "ERROR" in output

    async def test_export_metrics_http_error(self):
        """Test HTTP error handling."""
        import httpx

        with patch("cli.metrics_export.fetch_metrics", new_callable=AsyncMock) as mock_fetch:
            error = httpx.HTTPStatusError("404", request=MagicMock(), response=MagicMock(status_code=404, text="Not found"))
            mock_fetch.side_effect = error

            output, exit_code = await export_metrics()

            assert exit_code == 1
            assert "ERROR" in output or "404" in output

    async def test_export_metrics_custom_timeout(self):
        """Test custom timeout parameter."""
        mock_data = {
            "metrics": {
                "api.requests.total": {"value": 100, "timestamp": 123456}
            }
        }

        with patch("cli.metrics_export.fetch_metrics", new_callable=AsyncMock) as mock_fetch:
            mock_fetch.return_value = mock_data

            output, exit_code = await export_metrics(timeout=20)

            assert exit_code == 0
            assert mock_fetch.called
            # Verify the timeout was passed as second argument
            call_args = mock_fetch.call_args
            if call_args.args:
                # Check if second positional arg is timeout
                assert len(call_args.args) >= 2
                assert call_args.args[1] == 20


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
