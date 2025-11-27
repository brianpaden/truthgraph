# Monitoring & Health Check Guide

## Overview

The TruthGraph monitoring system provides comprehensive visibility into system health,
resource utilization, and operational metrics. This guide covers:

- Quick health checks
- CLI monitoring tools
- Available metrics
- Troubleshooting
- Operational procedures

## Quick Start

### 1. Check System Health

```bash
# Text format (colored, human-readable)
task health:check

# JSON format (for scripts/parsing)
task health:check:json
```

### 2. View Worker Status

```bash
# One-time status snapshot
task health:workers

# Live updates (press Ctrl+C to stop)
task health:workers:watch
```

### 3. Export Metrics

```bash
# JSON format (default)
task health:metrics

# Prometheus format
task health:metrics:prometheus

# CSV format
task health:metrics:csv
```

### 4. Comprehensive Status

```bash
# Shows health check + worker status
task health:status
```

## Health Check Endpoints

The API provides REST endpoints for health checks:

### GET /api/v1/health

Basic liveness check for load balancers and monitoring systems.

**Response** (always 200 OK if API is responding):
```json
{
  "status": "healthy",
  "timestamp": "2025-11-13T12:34:56Z",
  "uptime_seconds": 3600,
  "version": "2.0.0"
}
```

**Performance**: < 10ms

**Use Cases**:
- Docker health checks
- Load balancer heartbeats
- Quick availability verification

### GET /api/v1/health/detailed

Comprehensive health check with all service dependencies.

**Response** (200 OK for healthy, 503 for unhealthy):
```json
{
  "status": "healthy",
  "timestamp": "2025-11-13T12:34:56Z",
  "uptime_seconds": 3600,
  "version": "2.0.0",
  "services": {
    "database": {
      "status": "healthy",
      "message": "Connection OK",
      "response_time_ms": 5
    },
    "embedding_service": {
      "status": "healthy",
      "message": "Model loaded",
      "response_time_ms": 150
    },
    "nli_service": {
      "status": "healthy",
      "message": "Model loaded",
      "response_time_ms": 200
    },
    "workers": {
      "status": "healthy",
      "message": "3 active, 2 pending",
      "response_time_ms": 10
    }
  }
}
```

**Performance**: 100-200ms (concurrent checks)

**Status Codes**:
- **200 OK**: System is healthy or degraded
- **503 Service Unavailable**: Critical services are down

### GET /api/v1/metrics

Export all metrics in Prometheus text format.

**Response** (plain text):
```
# TruthGraph Metrics
# Generated at 1699879496.123456

# HELP api_requests_total Total API requests
# TYPE api_requests_total counter
api_requests_total 1234

# HELP api_request_duration_ms Request processing time
# TYPE api_request_duration_ms gauge
api_request_duration_ms 125

...
```

**Performance**: 50-200ms

**Use Cases**:
- Prometheus scraping
- Grafana dashboards
- Custom monitoring tools

### GET /api/v1/metrics/overview

Dashboard metrics summary (JSON format).

**Response**:
```json
{
  "health": { /* health check data */ },
  "process": { /* process metrics */ },
  "workers": { /* worker pool metrics */ },
  "metrics": { /* all current metrics */ },
  "timestamp": 1699879496.123456
}
```

## CLI Tools

### health_check.py

Quick health status with color-coded output.

**Usage**:
```bash
python -m cli.health_check [OPTIONS]

Options:
  --format {text|json}  Output format (default: text)
  --url URL            API base URL (default: http://localhost:8000)
  --timeout SECONDS    Request timeout (default: 5)
```

**Examples**:
```bash
# Show health status
python -m cli.health_check

# JSON output
python -m cli.health_check --format=json

# Check remote API
python -m cli.health_check --url=http://production-api:8000
```

**Exit Codes**:
- 0: Healthy
- 1: Degraded
- 2: Unhealthy

### metrics_export.py

Export metrics in multiple formats.

**Usage**:
```bash
python -m cli.metrics_export [OPTIONS]

Options:
  --format {json|prometheus|csv}  Output format (default: json)
  --metric NAME                   Specific metric (optional)
  --url URL                      API base URL (default: http://localhost:8000)
  --timeout SECONDS              Request timeout (default: 10)
```

**Examples**:
```bash
# Export all metrics as JSON
python -m cli.metrics_export --format=json

# Prometheus format
python -m cli.metrics_export --format=prometheus

# CSV export
python -m cli.metrics_export --format=csv > metrics.csv

# Save to file
python -m cli.metrics_export --format=prometheus > metrics.txt

# Specific metric
python -m cli.metrics_export --metric=api.requests.total
```

### worker_status.py

Display worker pool status and throughput metrics.

**Usage**:
```bash
python -m cli.worker_status [OPTIONS]

Options:
  --watch              Continuously update (press Ctrl+C to stop)
  --interval SECONDS   Refresh interval (default: 2)
  --url URL           API base URL (default: http://localhost:8000)
  --timeout SECONDS   Request timeout (default: 10)
```

**Examples**:
```bash
# Show current worker status
python -m cli.worker_status

# Live updates
python -m cli.worker_status --watch

# Faster updates
python -m cli.worker_status --watch --interval=1
```

**Output Example**:
```
Worker Pool Status
==================================================

Configuration:
  Pool Size: 5
  Result TTL: 3600 seconds

Current Status:
  Active Workers: 3
  Idle Workers: 2
  Pending Tasks: 2
  Total Tasks (lifetime): 456

Recent Throughput:
  Last 1 minute: 2.3 tasks/sec
  Last 5 minutes: 1.8 tasks/sec
  Last hour: 1.2 tasks/sec

Task Success Rate: 99.1% (450 success, 4 failed)
Average Task Duration: 850 ms

Recent Failed Tasks:
  - task_a1b2c3d4: Database connection timeout
  - task_e5f6g7h8: NLI service unavailable
```

## Metrics Reference

### System Metrics

**Process Memory**:
- `system.memory.rss.mb` - Resident set size (physical memory)
- `system.memory.percent` - Memory usage as percentage of total
- `system.cpu.percent` - CPU usage percentage

**File Descriptors** (Unix only):
- `system.open.file_descriptors` - Number of open file descriptors

### API Metrics

**Request Tracking**:
- `api.requests.total` - Total requests processed
- `api.requests.current_active` - Currently processing requests
- `api.request.duration_ms` - Request processing time (histogram)
- `api.requests.error_rate` - Percentage of requests resulting in errors

### Worker Pool Metrics

**Worker Status**:
- `workers.pool.size` - Configured pool size
- `workers.active.count` - Currently active workers
- `workers.idle.count` - Idle workers
- `workers.health.status` - Pool health status

**Queue Metrics**:
- `queue.tasks.total` - Total tasks processed
- `queue.tasks.pending` - Tasks waiting for processing
- `queue.tasks.processing` - Tasks being processed
- `queue.tasks.completed` - Successfully completed tasks
- `queue.tasks.failed` - Failed tasks
- `queue.throughput.tasks_per_second` - Current throughput

**Task Metrics**:
- `task.duration_ms` - Task processing time
- `task.error.rate` - Task failure rate percentage

### Container Metrics

**Resource Usage**:
- `container.{service}.cpu.percent` - CPU usage (0-100%)
- `container.{service}.memory.usage_mb` - Memory usage in MB
- `container.{service}.memory.percent` - Memory as % of limit
- `container.{service}.network.bytes_in` - Network bytes received
- `container.{service}.network.bytes_out` - Network bytes transmitted

**Container Health**:
- `container.{service}.status` - Container status (running, paused, etc.)
- `container.{service}.restart_count` - Number of restarts
- `container.{service}.uptime_seconds` - Container uptime

### Database Metrics

**Connection Pool**:
- `db.connection.pool.size` - Total pool size
- `db.connection.pool.active` - Active connections
- `db.connection.pool.idle` - Idle connections

**Performance**:
- `db.query.duration_ms` - Query execution time
- `db.health.status` - Database connectivity status

### ML Service Metrics

**Embedding Service**:
- `ml.embedding.available` - Service availability (true/false)
- `ml.embedding.duration_ms` - Generation time (histogram)
- `ml.cache.hit_rate` - Cache hit rate percentage

**NLI Service**:
- `ml.nli.available` - Service availability
- `ml.nli.duration_ms` - Inference time (histogram)

## Alert Thresholds

### Critical (Red)

- CPU > 80%
- Memory > 80%
- Error rate > 5%
- Task failure rate > 5%
- Queue depth > 50 tasks
- Event loop lag > 50ms
- Any service: unhealthy status

### Warning (Yellow)

- CPU 60-80%
- Memory 60-80%
- Error rate 1-5%
- Task failure rate 1-5%
- Queue depth 25-50 tasks
- Event loop lag 10-50ms
- Any service: degraded status

### Healthy (Green)

- CPU < 60%
- Memory < 60%
- Error rate < 1%
- Task failure rate < 1%
- Queue depth < 25 tasks
- Event loop lag < 10ms
- All services: healthy status

## Common Issues & Troubleshooting

See [troubleshooting.md](./troubleshooting.md) for solutions to common problems.

## Operational Runbooks

See [runbooks.md](./runbooks.md) for step-by-step procedures for common operations.

## Advanced Topics

### Using with Prometheus

The `/api/v1/metrics` endpoint outputs Prometheus-compatible metrics. To add to your
Prometheus configuration:

```yaml
scrape_configs:
  - job_name: 'truthgraph'
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: '/api/v1/metrics'
    scrape_interval: 10s
```

### Custom Metric Queries

Use the `/api/v1/metrics/timeseries` endpoint to retrieve historical data:

```bash
curl "http://localhost:8000/api/v1/metrics/timeseries?metric_name=api.requests.total&duration_seconds=3600"
```

### Listing Available Metrics

```bash
curl http://localhost:8000/api/v1/metrics/list
```

## Performance Guidelines

The monitoring system is designed to have minimal impact on application performance:

- **Collection Overhead**: < 2% CPU
- **Memory Usage**: ~1.9 MB for full metrics history
- **Health Check Response**: < 10ms (basic), < 200ms (detailed)
- **Metrics Export**: < 200ms

## Configuration

Default monitoring configuration (from environment variables):

```bash
METRICS_RETENTION_SECONDS=3600          # Keep 1 hour of metrics
METRICS_COLLECTION_INTERVAL_SECONDS=10  # Collect every 10 seconds
HEALTH_CHECK_TIMEOUT_SECONDS=5          # Timeout for service checks
DOCKER_STATS_ENABLED=true               # Enable container monitoring
```

## File Locations

- CLI Tools: `cli/health_check.py`, `cli/metrics_export.py`, `cli/worker_status.py`
- Monitoring Code: `truthgraph/monitoring/`
- API Endpoints: `truthgraph/api/metrics_routes.py`
- Tests: `tests/unit/test_monitoring/`

## Further Reading

- [Metrics Reference](./metrics_reference.md) - Complete metrics documentation
- [Troubleshooting Guide](./troubleshooting.md) - Common issues and solutions
- [Operational Runbooks](./runbooks.md) - Step-by-step procedures
- [Health Monitoring Specification](../../planning/phases/phase_2/handoffs/v0-6-health-monitoring-handoff.md)
