#!/usr/bin/env python
"""CLI tool for exporting metrics in various formats.

Usage:
    python -m cli.metrics_export [--format=json|prometheus|csv] [--metric=<name>]
                                  [--url=http://localhost:8000]
"""

import argparse
import asyncio
import csv
import json
import sys
from datetime import datetime, timedelta
from io import StringIO
from typing import Any

try:
    import httpx
except ImportError:
    print("ERROR: httpx not installed. Install with: pip install httpx")
    sys.exit(1)

try:
    from rich.console import Console
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False


async def fetch_metrics(url: str, timeout: int = 10) -> dict[str, Any]:
    """Fetch metrics from API endpoint.

    Args:
        url: API base URL
        timeout: Request timeout in seconds

    Returns:
        Metrics dictionary
    """
    metrics_url = f"{url}/api/v1/metrics/overview"

    async with httpx.AsyncClient(timeout=timeout) as client:
        response = await client.get(metrics_url)
        response.raise_for_status()
        return response.json()


async def fetch_prometheus(url: str, timeout: int = 10) -> str:
    """Fetch metrics in Prometheus format.

    Args:
        url: API base URL
        timeout: Request timeout in seconds

    Returns:
        Prometheus-formatted metrics string
    """
    metrics_url = f"{url}/api/v1/metrics"

    async with httpx.AsyncClient(timeout=timeout) as client:
        response = await client.get(metrics_url)
        response.raise_for_status()
        return response.text


async def fetch_timeseries(
    url: str, metric_name: str, duration_seconds: int = 3600, timeout: int = 10
) -> dict[str, Any]:
    """Fetch time-series data for a specific metric.

    Args:
        url: API base URL
        metric_name: Name of metric to fetch
        duration_seconds: How far back to look
        timeout: Request timeout in seconds

    Returns:
        Time-series data dictionary
    """
    timeseries_url = (
        f"{url}/api/v1/metrics/timeseries?metric_name={metric_name}&duration_seconds={duration_seconds}"
    )

    async with httpx.AsyncClient(timeout=timeout) as client:
        response = await client.get(timeseries_url)
        response.raise_for_status()
        return response.json()


def format_json(data: dict[str, Any], pretty: bool = True) -> str:
    """Format data as JSON.

    Args:
        data: Data to format
        pretty: Whether to pretty-print

    Returns:
        JSON string
    """
    indent = 2 if pretty else None
    return json.dumps(data, indent=indent, default=str)


def format_csv(data: dict[str, Any]) -> str:
    """Format metrics as CSV.

    Args:
        data: Metrics data

    Returns:
        CSV string
    """
    output = StringIO()
    writer = csv.writer(output)

    # Extract metrics from the data structure
    metrics = data.get("metrics", {})

    # Write header
    writer.writerow(["metric_name", "value", "timestamp", "labels"])

    # Write metrics
    for metric_name, metric_data in metrics.items():
        if isinstance(metric_data, dict):
            value = metric_data.get("value", "")
            timestamp = metric_data.get("timestamp", "")
            labels = metric_data.get("labels", {})
            labels_str = json.dumps(labels) if labels else ""

            writer.writerow([metric_name, value, timestamp, labels_str])

    return output.getvalue()


def format_prometheus_summary(prometheus_text: str) -> str:
    """Parse and summarize Prometheus format metrics.

    Args:
        prometheus_text: Raw Prometheus format text

    Returns:
        Summarized text
    """
    lines = prometheus_text.split("\n")
    metrics = {}

    for line in lines:
        if line.startswith("#"):
            continue
        if not line.strip():
            continue

        # Parse metric line (simplified)
        parts = line.split(" ")
        if len(parts) >= 2:
            metric_name = parts[0]
            try:
                value = float(parts[-1])
                metrics[metric_name] = value
            except (ValueError, IndexError):
                pass

    # Format as summary
    lines = ["# Prometheus Metrics Summary", f"# Total metrics: {len(metrics)}", ""]

    for name, value in sorted(metrics.items()):
        lines.append(f"{name} {value}")

    return "\n".join(lines)


async def export_metrics(
    url: str = "http://localhost:8000",
    format_type: str = "json",
    metric_name: str | None = None,
    timeout: int = 10,
) -> tuple[str, int]:
    """Export metrics in specified format.

    Args:
        url: API base URL
        format_type: Output format ('json', 'prometheus', 'csv')
        metric_name: Specific metric to export (optional)
        timeout: Request timeout in seconds

    Returns:
        Tuple of (output_string, exit_code)
    """
    try:
        if format_type == "prometheus":
            prometheus_text = await fetch_prometheus(url, timeout)
            return prometheus_text, 0

        elif format_type == "csv":
            metrics_data = await fetch_metrics(url, timeout)
            csv_output = format_csv(metrics_data)
            return csv_output, 0

        else:  # json (default)
            if metric_name:
                # Fetch specific metric time-series
                timeseries_data = await fetch_timeseries(url, metric_name, timeout=timeout)
                output = format_json(timeseries_data)
            else:
                # Fetch all metrics
                metrics_data = await fetch_metrics(url, timeout)
                output = format_json(metrics_data)
            return output, 0

    except httpx.ConnectError:
        error_msg = f"ERROR: Could not connect to API at {url}\nMake sure the API is running (task dev)"
        return error_msg, 1
    except httpx.TimeoutException:
        error_msg = f"ERROR: Request to {url} timed out after {timeout} seconds"
        return error_msg, 1
    except httpx.HTTPStatusError as e:
        error_msg = f"ERROR: API returned HTTP {e.response.status_code}\n{e.response.text}"
        return error_msg, 1
    except Exception as e:
        error_msg = f"ERROR: {e}"
        return error_msg, 1


def main() -> None:
    """Main entry point for CLI."""
    parser = argparse.ArgumentParser(
        description="Export TruthGraph metrics in various formats",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  metrics_export.py                     Export all metrics as JSON
  metrics_export.py --format=prometheus Export in Prometheus format
  metrics_export.py --format=csv        Export as CSV
  metrics_export.py --metric=api.requests.total  Export specific metric
  metrics_export.py --format=prometheus > metrics.txt  Save to file
        """,
    )

    parser.add_argument(
        "--format",
        choices=["json", "prometheus", "csv"],
        default="json",
        help="Output format (default: json)",
    )
    parser.add_argument(
        "--metric",
        help="Specific metric name to export (optional, requires timeseries endpoint)",
    )
    parser.add_argument(
        "--url",
        default="http://localhost:8000",
        help="API base URL (default: http://localhost:8000)",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=10,
        help="Request timeout in seconds (default: 10)",
    )

    args = parser.parse_args()

    # Run async export
    output, exit_code = asyncio.run(
        export_metrics(
            url=args.url,
            format_type=args.format,
            metric_name=args.metric,
            timeout=args.timeout,
        )
    )

    print(output)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
