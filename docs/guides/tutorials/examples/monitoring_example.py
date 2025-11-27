"""Health Monitoring Example.

This example demonstrates comprehensive health monitoring and metrics collection
for TruthGraph, including:
- System health checks
- Performance metrics tracking
- Rate limit monitoring
- Alerting on issues
- Metrics export

Requirements:
    pip install httpx

Usage:
    python monitoring_example.py

Author: TruthGraph Team
License: MIT
"""

import time
from collections import deque
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional

import httpx

BASE_URL = "http://localhost:8000"


@dataclass
class HealthMetrics:
    """Health metrics container."""

    timestamp: datetime
    status: str
    services: Dict[str, Any]
    response_time_ms: float


@dataclass
class PerformanceMetrics:
    """Performance metrics container."""

    operation: str
    duration_ms: float
    success: bool
    timestamp: datetime
    error: Optional[str] = None


class HealthMonitor:
    """
    Monitor TruthGraph system health and performance.

    Features:
    - Periodic health checks
    - Performance metrics collection
    - Rate limit monitoring
    - Alerting on degradation
    - Metrics export

    Example:
        >>> monitor = HealthMonitor()
        >>> monitor.start_monitoring(interval=60)
        >>> # ... later ...
        >>> monitor.stop_monitoring()
        >>> print(monitor.get_report())
    """

    def __init__(self, base_url: str = BASE_URL):
        """Initialize health monitor."""
        self.base_url = base_url
        self.client = httpx.Client(timeout=10.0)
        self.health_history: deque = deque(maxlen=100)
        self.performance_metrics: List[PerformanceMetrics] = []
        self.monitoring = False

    def check_health(self) -> Optional[HealthMetrics]:
        """
        Perform health check.

        Returns:
            HealthMetrics or None on failure
        """
        start = time.time()

        try:
            response = self.client.get(f"{self.base_url}/health")
            response_time = (time.time() - start) * 1000

            if response.status_code == 200:
                data = response.json()
                metrics = HealthMetrics(
                    timestamp=datetime.now(),
                    status=data.get("status", "unknown"),
                    services=data.get("services", {}),
                    response_time_ms=response_time,
                )

                self.health_history.append(metrics)
                return metrics
            else:
                return None

        except Exception as e:
            print(f"Health check failed: {e}")
            return None

    def record_operation(
        self, operation: str, duration_ms: float, success: bool, error: Optional[str] = None
    ):
        """
        Record operation performance metrics.

        Args:
            operation: Operation name
            duration_ms: Duration in milliseconds
            success: Whether operation succeeded
            error: Error message if failed
        """
        metric = PerformanceMetrics(
            operation=operation,
            duration_ms=duration_ms,
            success=success,
            timestamp=datetime.now(),
            error=error,
        )

        self.performance_metrics.append(metric)

    def get_rate_limit_stats(self) -> Optional[Dict[str, Any]]:
        """Get rate limit statistics."""
        try:
            response = self.client.get(f"{self.base_url}/rate-limit-stats")
            return response.json() if response.status_code == 200 else None
        except:
            return None

    def check_system_status(self) -> Dict[str, Any]:
        """
        Comprehensive system status check.

        Returns:
            Status report dictionary
        """
        print("\nPerforming system status check...")

        # Health check
        health = self.check_health()
        health_status = health.status if health else "unhealthy"

        # Rate limit check
        rate_stats = self.get_rate_limit_stats()

        # Performance summary
        perf_summary = self._get_performance_summary()

        status = {
            "timestamp": datetime.now().isoformat(),
            "overall_status": health_status,
            "health": {
                "status": health_status,
                "response_time_ms": health.response_time_ms if health else None,
                "services": health.services if health else {},
            },
            "rate_limits": rate_stats.get("rate_limit_statistics", {}) if rate_stats else {},
            "performance": perf_summary,
        }

        return status

    def start_monitoring(self, interval: int = 60):
        """
        Start periodic monitoring.

        Args:
            interval: Check interval in seconds
        """
        print(f"\nStarting health monitoring (interval: {interval}s)")
        print("Press Ctrl+C to stop...\n")

        self.monitoring = True

        try:
            while self.monitoring:
                health = self.check_health()

                if health:
                    status_symbol = "✓" if health.status == "healthy" else "✗"
                    print(
                        f"{status_symbol} [{health.timestamp.strftime('%H:%M:%S')}] "
                        f"Status: {health.status}, "
                        f"Response: {health.response_time_ms:.2f}ms"
                    )

                    # Check for degradation
                    if health.status != "healthy":
                        self._alert_degradation(health)

                else:
                    print(f"✗ [{datetime.now().strftime('%H:%M:%S')}] Health check failed!")

                time.sleep(interval)

        except KeyboardInterrupt:
            print("\n\nMonitoring stopped by user")
            self.monitoring = False

    def stop_monitoring(self):
        """Stop periodic monitoring."""
        self.monitoring = False

    def get_report(self) -> str:
        """
        Generate comprehensive monitoring report.

        Returns:
            Report string
        """
        report = []
        report.append("\n" + "=" * 80)
        report.append("TRUTHGRAPH MONITORING REPORT")
        report.append("=" * 80)

        # Health summary
        report.append("\n--- Health Summary ---")
        if self.health_history:
            recent_health = list(self.health_history)
            total_checks = len(recent_health)
            healthy_checks = sum(1 for h in recent_health if h.status == "healthy")
            avg_response = sum(h.response_time_ms for h in recent_health) / total_checks

            report.append(f"Total Checks: {total_checks}")
            report.append(f"Healthy: {healthy_checks} ({healthy_checks / total_checks * 100:.1f}%)")
            report.append(f"Average Response Time: {avg_response:.2f}ms")

            # Latest status
            latest = recent_health[-1]
            report.append(f"\nLatest Status: {latest.status}")
            report.append(f"Timestamp: {latest.timestamp}")

            # Service health
            report.append("\nService Health:")
            for service, status in latest.services.items():
                svc_status = status.get("status", "unknown")
                svc_latency = status.get("latency_ms", "N/A")
                report.append(f"  - {service}: {svc_status} (latency: {svc_latency}ms)")
        else:
            report.append("No health data collected")

        # Performance summary
        report.append("\n--- Performance Summary ---")
        perf_summary = self._get_performance_summary()

        if perf_summary:
            report.append(f"Total Operations: {perf_summary['total_operations']}")
            report.append(f"Success Rate: {perf_summary['success_rate']:.1f}%")
            report.append(f"Average Duration: {perf_summary['avg_duration_ms']:.2f}ms")

            report.append("\nBy Operation:")
            for op, metrics in perf_summary.get("by_operation", {}).items():
                report.append(f"  {op}:")
                report.append(f"    Count: {metrics['count']}")
                report.append(f"    Success: {metrics['success_rate']:.1f}%")
                report.append(f"    Avg Duration: {metrics['avg_duration_ms']:.2f}ms")
        else:
            report.append("No performance data collected")

        report.append("\n" + "=" * 80)

        return "\n".join(report)

    def export_metrics(self, format: str = "json") -> str:
        """
        Export metrics in specified format.

        Args:
            format: Export format ("json", "csv", "prometheus")

        Returns:
            Formatted metrics string
        """
        if format == "json":
            import json

            return json.dumps(
                {
                    "health_history": [
                        {
                            "timestamp": h.timestamp.isoformat(),
                            "status": h.status,
                            "response_time_ms": h.response_time_ms,
                        }
                        for h in self.health_history
                    ],
                    "performance_metrics": [
                        {
                            "operation": m.operation,
                            "duration_ms": m.duration_ms,
                            "success": m.success,
                            "timestamp": m.timestamp.isoformat(),
                        }
                        for m in self.performance_metrics
                    ],
                },
                indent=2,
            )

        elif format == "csv":
            # Simple CSV export
            lines = ["timestamp,status,response_time_ms"]
            for h in self.health_history:
                lines.append(f"{h.timestamp.isoformat()},{h.status},{h.response_time_ms}")
            return "\n".join(lines)

        else:
            return "Unsupported format"

    def _get_performance_summary(self) -> Dict[str, Any]:
        """Get performance metrics summary."""
        if not self.performance_metrics:
            return {}

        total = len(self.performance_metrics)
        successful = sum(1 for m in self.performance_metrics if m.success)
        avg_duration = sum(m.duration_ms for m in self.performance_metrics) / total

        # Group by operation
        by_operation = {}
        for metric in self.performance_metrics:
            if metric.operation not in by_operation:
                by_operation[metric.operation] = []
            by_operation[metric.operation].append(metric)

        operation_summaries = {}
        for op, metrics in by_operation.items():
            op_successful = sum(1 for m in metrics if m.success)
            op_avg_duration = sum(m.duration_ms for m in metrics) / len(metrics)

            operation_summaries[op] = {
                "count": len(metrics),
                "success_rate": (op_successful / len(metrics)) * 100,
                "avg_duration_ms": op_avg_duration,
            }

        return {
            "total_operations": total,
            "success_rate": (successful / total) * 100,
            "avg_duration_ms": avg_duration,
            "by_operation": operation_summaries,
        }

    def _alert_degradation(self, health: HealthMetrics):
        """Alert on system degradation."""
        print("\n⚠️  ALERT: System degraded!")
        print(f"   Status: {health.status}")
        print(f"   Time: {health.timestamp}")

        for service, status in health.services.items():
            if status.get("status") != "healthy":
                print(f"   - {service}: {status.get('status')}")


def main():
    """Run monitoring examples."""
    print("\n" + "=" * 80)
    print("TruthGraph - Health Monitoring Example")
    print("=" * 80)

    monitor = HealthMonitor()

    # Example 1: Single health check
    print("\n--- Example 1: Single Health Check ---")
    health = monitor.check_health()
    if health:
        print(f"Status: {health.status}")
        print(f"Response Time: {health.response_time_ms:.2f}ms")
        print("\nServices:")
        for service, status in health.services.items():
            print(f"  - {service}: {status.get('status')}")

    # Example 2: System status
    print("\n--- Example 2: System Status Check ---")
    status = monitor.check_system_status()
    print(f"Overall Status: {status['overall_status']}")

    # Example 3: Record operations
    print("\n--- Example 3: Recording Operations ---")
    for i in range(5):
        start = time.time()
        # Simulate operation
        time.sleep(0.1)
        duration = (time.time() - start) * 1000

        monitor.record_operation(operation="verify_claim", duration_ms=duration, success=True)
        print(f"  Recorded operation {i + 1}: {duration:.2f}ms")

    # Example 4: Generate report
    print("\n--- Example 4: Monitoring Report ---")
    print(monitor.get_report())

    # Example 5: Continuous monitoring (commented out)
    print("\n--- Example 5: Continuous Monitoring ---")
    print("To enable continuous monitoring, uncomment the following line:")
    print("# monitor.start_monitoring(interval=30)")

    print("\n" + "=" * 80)
    print("Monitoring examples completed!")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
