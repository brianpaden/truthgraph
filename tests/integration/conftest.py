"""Shared fixtures and configuration for integration tests.

This module provides fixtures that are automatically available to all integration
tests, including singleton reset to prevent event loop conflicts.
"""

import pytest


@pytest.fixture(autouse=True)
def reset_singletons():
    """Reset singleton instances before each test to avoid event loop conflicts.

    When TestClient creates a new event loop for each test, singleton objects
    (like asyncio.Queue in TaskQueue) become bound to old event loops, causing
    "bound to a different event loop" RuntimeError.

    This fixture resets key singleton instances before and after each test to
    ensure they are recreated with the correct event loop.

    Affected singletons:
    - TaskQueue: Contains asyncio.Queue which is event loop-bound
    - MetricsCollector: May start background tasks tied to event loop
    - HealthChecker: Similar to MetricsCollector

    See: https://github.com/encode/starlette/issues/440
    """
    # Import modules (not instances) to access their private singleton variables
    import truthgraph.workers.task_queue as tq_module
    import truthgraph.monitoring.metrics_collector as mc_module

    # Import health checker module if it has singleton
    try:
        import truthgraph.monitoring.health as health_module

        has_health_singleton = hasattr(health_module, "_health_checker_instance")
    except ImportError:
        has_health_singleton = False

    # Reset singletons before test
    tq_module._queue_instance = None
    mc_module._metrics_collector_instance = None
    if has_health_singleton:
        health_module._health_checker_instance = None  # type: ignore

    yield

    # Clean up after test
    tq_module._queue_instance = None
    mc_module._metrics_collector_instance = None
    if has_health_singleton:
        health_module._health_checker_instance = None  # type: ignore
