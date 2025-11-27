#!/usr/bin/env python
"""CLI tool for displaying worker pool status.

Usage:
    python -m cli.worker_status [--watch] [--interval=2] [--url=http://localhost:8000]
"""

import argparse
import asyncio
import sys
import time
from typing import Any

try:
    import httpx
except ImportError:
    print("ERROR: httpx not installed. Install with: pip install httpx")
    sys.exit(1)

try:
    from rich.console import Console
    from rich.layout import Layout
    from rich.live import Live
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text

    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False
    print("WARNING: rich library not available, using plain text output")


async def fetch_worker_status(url: str, timeout: int = 10) -> dict[str, Any]:
    """Fetch worker pool status from API.

    Args:
        url: API base URL
        timeout: Request timeout in seconds

    Returns:
        Worker status dictionary
    """
    metrics_url = f"{url}/api/v1/metrics/overview"

    async with httpx.AsyncClient(timeout=timeout) as client:
        response = await client.get(metrics_url)
        response.raise_for_status()
        data = response.json()
        return data.get("workers", {})


def get_status_color(status: str) -> str:
    """Get color for status string."""
    if not RICH_AVAILABLE:
        return ""

    status_lower = status.lower()
    if status_lower == "healthy":
        return "[green]"
    elif status_lower == "degraded":
        return "[yellow]"
    else:
        return "[red]"


def format_worker_status_text(worker_data: dict[str, Any], console: Console | None = None) -> str:
    """Format worker status as plain text.

    Args:
        worker_data: Worker status data
        console: Rich console (optional)

    Returns:
        Formatted text
    """
    lines = []
    lines.append("\nWorker Pool Status")
    lines.append("=" * 50)

    # Configuration section
    lines.append("\nConfiguration:")
    pool_size = worker_data.get("pool_size", "N/A")
    result_ttl = worker_data.get("result_ttl_seconds", "N/A")
    lines.append(f"  Pool Size: {pool_size}")
    lines.append(f"  Result TTL: {result_ttl} seconds")

    # Current status section
    lines.append("\nCurrent Status:")
    active_workers = worker_data.get("active_workers", 0)
    idle_workers = worker_data.get("idle_workers", 0)
    pending_tasks = worker_data.get("pending_tasks", 0)
    total_tasks = worker_data.get("total_tasks_lifetime", 0)

    lines.append(f"  Active Workers: {active_workers}")
    lines.append(f"  Idle Workers: {idle_workers}")
    lines.append(f"  Pending Tasks: {pending_tasks}")
    lines.append(f"  Total Tasks (lifetime): {total_tasks}")

    # Throughput section
    lines.append("\nRecent Throughput:")
    throughput_1min = worker_data.get("throughput_1min_tasks_per_sec", "N/A")
    throughput_5min = worker_data.get("throughput_5min_tasks_per_sec", "N/A")
    throughput_1hour = worker_data.get("throughput_1hour_tasks_per_sec", "N/A")

    lines.append(f"  Last 1 minute: {throughput_1min} tasks/sec")
    lines.append(f"  Last 5 minutes: {throughput_5min} tasks/sec")
    lines.append(f"  Last hour: {throughput_1hour} tasks/sec")

    # Success rate section
    lines.append("\nTask Success Rate:")
    success_rate = worker_data.get("task_success_rate_percent", "N/A")
    successful_tasks = worker_data.get("successful_tasks", 0)
    failed_tasks = worker_data.get("failed_tasks", 0)

    lines.append(f"  {success_rate}% ({successful_tasks} success, {failed_tasks} failed)")

    # Average duration section
    avg_duration = worker_data.get("average_task_duration_ms", "N/A")
    lines.append(f"\nAverage Task Duration: {avg_duration} ms")

    # Recent failed tasks section
    failed_tasks_list = worker_data.get("recent_failed_tasks", [])
    if failed_tasks_list:
        lines.append("\nRecent Failed Tasks:")
        for task in failed_tasks_list[:5]:  # Show up to 5 recent failures
            task_id = task.get("task_id", "unknown")
            reason = task.get("error", "Unknown error")
            lines.append(f"  - {task_id}: {reason}")
    else:
        lines.append("\nRecent Failed Tasks: None")

    lines.append("")
    return "\n".join(lines)


def create_worker_status_table(worker_data: dict[str, Any]) -> Table:
    """Create a rich Table for worker status.

    Args:
        worker_data: Worker status data

    Returns:
        Rich Table object
    """
    table = Table(title="Worker Pool Status", show_header=True, header_style="bold cyan")

    table.add_column("Metric", style="cyan")
    table.add_column("Value", justify="right")

    # Add rows
    active = worker_data.get("active_workers", 0)
    idle = worker_data.get("idle_workers", 0)
    pool_size = worker_data.get("pool_size", "N/A")

    # Color code worker utilization
    utilization = active / pool_size if isinstance(pool_size, int) and pool_size > 0 else 0
    if utilization > 0.8:
        worker_color = "[red]"
    elif utilization > 0.5:
        worker_color = "[yellow]"
    else:
        worker_color = "[green]"

    table.add_row("Pool Size", str(pool_size))
    table.add_row(f"{worker_color}Active Workers[/]", str(active))
    table.add_row(f"{worker_color}Idle Workers[/]", str(idle))
    table.add_row("Pending Tasks", str(worker_data.get("pending_tasks", 0)))
    table.add_row(
        "Total Tasks (lifetime)",
        str(worker_data.get("total_tasks_lifetime", 0)),
    )

    table.add_row("", "")  # Separator

    table.add_row(
        "Throughput (1 min)",
        f"{worker_data.get('throughput_1min_tasks_per_sec', 'N/A')} tasks/sec",
    )
    table.add_row(
        "Throughput (5 min)",
        f"{worker_data.get('throughput_5min_tasks_per_sec', 'N/A')} tasks/sec",
    )
    table.add_row(
        "Throughput (1 hour)",
        f"{worker_data.get('throughput_1hour_tasks_per_sec', 'N/A')} tasks/sec",
    )

    table.add_row("", "")  # Separator

    success_rate = worker_data.get("task_success_rate_percent", "N/A")
    if isinstance(success_rate, (int, float)):
        if success_rate >= 99:
            success_color = "[green]"
        elif success_rate >= 95:
            success_color = "[yellow]"
        else:
            success_color = "[red]"
        table.add_row(f"{success_color}Success Rate[/]", f"{success_rate}%")
    else:
        table.add_row("Success Rate", str(success_rate))

    table.add_row(
        "Average Task Duration",
        f"{worker_data.get('average_task_duration_ms', 'N/A')} ms",
    )

    return table


async def display_worker_status(
    url: str = "http://localhost:8000",
    watch: bool = False,
    interval: int = 2,
    timeout: int = 10,
) -> int:
    """Display worker pool status.

    Args:
        url: API base URL
        watch: Whether to continuously watch (refresh)
        interval: Refresh interval in seconds
        timeout: Request timeout in seconds

    Returns:
        Exit code (0 for success)
    """
    console = Console() if RICH_AVAILABLE else None

    try:
        if watch:
            # Watch mode with live updates
            if console:
                with Live(console=console, refresh_per_second=1) as live:
                    while True:
                        try:
                            worker_data = await fetch_worker_status(url, timeout)
                            table = create_worker_status_table(worker_data)

                            # Create layout
                            layout = Layout()
                            layout.split(
                                Layout(
                                    Panel(
                                        table,
                                        title="[bold blue]Worker Pool Status (Live)[/bold blue]",
                                        border_style="blue",
                                    )
                                ),
                                Layout(
                                    Text(
                                        f"[dim]Last updated: {time.strftime('%H:%M:%S')} | "
                                        f"Press Ctrl+C to stop[/dim]",
                                        style="dim",
                                    ),
                                    size=3,
                                ),
                            )

                            live.update(layout)
                            await asyncio.sleep(interval)

                        except httpx.ConnectError:
                            live.update(
                                Panel(
                                    "[red]ERROR: Could not connect to API[/red]",
                                    title="[bold red]Connection Error[/bold red]",
                                    border_style="red",
                                )
                            )
                            await asyncio.sleep(interval)

            else:
                # Plain text watch mode
                while True:
                    try:
                        worker_data = await fetch_worker_status(url, timeout)
                        output = format_worker_status_text(worker_data)
                        print(output)
                        print(f"\n[{time.strftime('%H:%M:%S')}] Updating every {interval}s...")
                        await asyncio.sleep(interval)
                    except httpx.ConnectError:
                        print(f"ERROR: Could not connect to API at {url}")
                        await asyncio.sleep(interval)

        else:
            # Single display
            worker_data = await fetch_worker_status(url, timeout)

            if console:
                table = create_worker_status_table(worker_data)
                console.print(table)
            else:
                output = format_worker_status_text(worker_data)
                print(output)

        return 0

    except httpx.ConnectError:
        error_msg = (
            f"ERROR: Could not connect to API at {url}\nMake sure the API is running (task dev)"
        )
        if console:
            console.print(f"[red]{error_msg}[/red]")
        else:
            print(error_msg)
        return 1
    except httpx.TimeoutException:
        error_msg = f"ERROR: Request to {url} timed out after {timeout} seconds"
        if console:
            console.print(f"[red]{error_msg}[/red]")
        else:
            print(error_msg)
        return 1
    except KeyboardInterrupt:
        if console:
            console.print("\n[dim]Watch stopped[/dim]")
        else:
            print("\nWatch stopped")
        return 0
    except Exception as e:
        error_msg = f"ERROR: {e}"
        if console:
            console.print(f"[red]{error_msg}[/red]")
        else:
            print(error_msg)
        return 1


def main() -> None:
    """Main entry point for CLI."""
    parser = argparse.ArgumentParser(
        description="Display TruthGraph worker pool status",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  worker_status.py                   Show current worker status
  worker_status.py --watch           Continuously update status (Ctrl+C to stop)
  worker_status.py --watch --interval=5  Update every 5 seconds
  worker_status.py --url=http://api:8000  Check remote API instance
        """,
    )

    parser.add_argument(
        "--watch",
        action="store_true",
        help="Continuously update status (press Ctrl+C to stop)",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=2,
        help="Refresh interval in seconds (default: 2)",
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

    # Run async worker status
    exit_code = asyncio.run(
        display_worker_status(
            url=args.url,
            watch=args.watch,
            interval=args.interval,
            timeout=args.timeout,
        )
    )

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
