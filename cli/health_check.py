#!/usr/bin/env python
"""CLI tool for quick health status checks.

Usage:
    python -m cli.health_check [--format=text|json] [--url=http://localhost:8000]
"""

import argparse
import asyncio
import json
import sys
from datetime import datetime
from typing import Any

try:
    import httpx
except ImportError:
    print("ERROR: httpx not installed. Install with: pip install httpx")
    sys.exit(1)

try:
    from rich.console import Console
    from rich.table import Table
    from rich.text import Text
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False
    print("WARNING: rich library not available, using plain text output")


def get_status_color(status: str) -> str:
    """Get color code for status string."""
    if not RICH_AVAILABLE:
        return ""

    status_lower = status.lower()
    if status_lower == "healthy":
        return "[green]"
    elif status_lower == "degraded":
        return "[yellow]"
    else:
        return "[red]"


def format_uptime(seconds: int) -> str:
    """Format uptime in human-readable format."""
    days = seconds // 86400
    hours = (seconds % 86400) // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60

    parts = []
    if days > 0:
        parts.append(f"{days}d")
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0:
        parts.append(f"{minutes}m")
    if secs > 0 or not parts:
        parts.append(f"{secs}s")

    return " ".join(parts)


async def check_health(
    url: str = "http://localhost:8000",
    format_type: str = "text",
    timeout: int = 5,
) -> int:
    """Check system health and display results.

    Args:
        url: API base URL
        format_type: Output format ('text' or 'json')
        timeout: Request timeout in seconds

    Returns:
        Exit code (0 for healthy, 1 for degraded, 2 for unhealthy)
    """
    health_url = f"{url}/api/v1/health/detailed"

    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(health_url)

            if response.status_code != 200 and response.status_code != 503:
                print(f"ERROR: Failed to fetch health status (HTTP {response.status_code})")
                return 2

            data = response.json()

            if format_type == "json":
                print(json.dumps(data, indent=2))
                status = data.get("status", "unknown").lower()
                return 0 if status == "healthy" else (1 if status == "degraded" else 2)

            # Text format with rich
            console = Console() if RICH_AVAILABLE else None

            status = data.get("status", "unknown")
            uptime_seconds = data.get("uptime_seconds", 0)
            timestamp = data.get("timestamp", datetime.now().isoformat())
            services = data.get("services", {})

            # Print header
            if console:
                console.print("\n[bold]TruthGraph System Health Check[/bold]")
                console.print("[dim]=" * 50)
            else:
                print("\nTruthGraph System Health Check")
                print("=" * 50)

            # Print overall status
            if console:
                status_color = get_status_color(status)
                console.print(f"\nOverall Status: {status_color}{status.upper()}[/]")
            else:
                print(f"\nOverall Status: {status.upper()}")

            # Print uptime
            uptime_str = format_uptime(uptime_seconds)
            if console:
                console.print(f"Uptime: {uptime_str}")
            else:
                print(f"Uptime: {uptime_str}")

            # Print services
            if console:
                console.print("\n[bold]Services:[/bold]")
                table = Table(show_header=True, header_style="bold")
                table.add_column("Service", style="cyan")
                table.add_column("Status", style="magenta")
                table.add_column("Response Time", justify="right")
                table.add_column("Details")

                for svc_name, svc_data in services.items():
                    svc_status = svc_data.get("status", "unknown")
                    color = get_status_color(svc_status)
                    response_time = svc_data.get("response_time_ms")
                    message = svc_data.get("message", "")

                    # Format response time
                    if response_time is not None:
                        response_time_str = f"{response_time}ms"
                    else:
                        response_time_str = "N/A"

                    # Format service name (replace underscores with spaces)
                    display_name = svc_name.replace("_", " ").title()

                    table.add_row(
                        display_name,
                        f"{color}{svc_status.upper()}[/]",
                        response_time_str,
                        message,
                    )

                console.print(table)
            else:
                print("\nServices:")
                for svc_name, svc_data in services.items():
                    svc_status = svc_data.get("status", "unknown")
                    response_time = svc_data.get("response_time_ms")
                    message = svc_data.get("message", "")

                    response_time_str = f"{response_time}ms" if response_time else "N/A"
                    display_name = svc_name.replace("_", " ").title()

                    print(f"  {display_name}: {svc_status.upper()} ({response_time_str})")
                    if message:
                        print(f"    Message: {message}")

            # Print timestamp
            if console:
                console.print(f"\n[dim]Last Check: {timestamp}[/dim]\n")
            else:
                print(f"\nLast Check: {timestamp}\n")

            # Determine exit code based on status
            status_lower = status.lower()
            if status_lower == "healthy":
                return 0
            elif status_lower == "degraded":
                return 1
            else:
                return 2

    except httpx.ConnectError:
        print(f"ERROR: Could not connect to API at {url}")
        print("Make sure the API is running (task dev)")
        return 2
    except httpx.TimeoutException:
        print(f"ERROR: Request to {url} timed out after {timeout} seconds")
        return 2
    except json.JSONDecodeError:
        print("ERROR: Invalid JSON response from API")
        return 2
    except Exception as e:
        print(f"ERROR: {e}")
        return 2


def main() -> None:
    """Main entry point for CLI."""
    parser = argparse.ArgumentParser(
        description="Check TruthGraph system health status",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  health_check.py                        Show health status in text format
  health_check.py --format=json         Output health status as JSON
  health_check.py --url=http://api:8000 Check remote API instance
        """,
    )

    parser.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Output format (default: text)",
    )
    parser.add_argument(
        "--url",
        default="http://localhost:8000",
        help="API base URL (default: http://localhost:8000)",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=5,
        help="Request timeout in seconds (default: 5)",
    )

    args = parser.parse_args()

    # Run async health check
    exit_code = asyncio.run(
        check_health(
            url=args.url,
            format_type=args.format,
            timeout=args.timeout,
        )
    )

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
