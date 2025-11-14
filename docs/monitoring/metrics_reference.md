# Complete Metrics Reference

This document provides comprehensive documentation for all 80+ metrics collected
by the TruthGraph monitoring system.

## Table of Contents

1. [API Metrics](#api-metrics)
2. [System Metrics](#system-metrics)
3. [Worker Pool Metrics](#worker-pool-metrics)
4. [Container Metrics](#container-metrics)
5. [Database Metrics](#database-metrics)
6. [ML Service Metrics](#ml-service-metrics)
7. [Monitoring System Metrics](#monitoring-system-metrics)

---

## API Metrics

Metrics related to API request processing and performance.

### api.requests.total

**Type**: Counter (monotonically increasing)
**Unit**: requests
**Collection**: Request middleware
**Normal Range**: Increases over time (varies by load)
**Alert Threshold**: No fixed threshold

**Description**:
Total number of API requests processed since application startup.

**Example**:
```
api_requests_total 5432
```

**Use Cases**:
- Track overall API traffic volume
- Calculate request rate (requests per second)
- Detect API usage changes

---

### api.requests.current_active

**Type**: Gauge
**Unit**: count
**Collection**: Middleware entry/exit tracking
**Normal Range**: 0-50 for typical load
**Alert Threshold**: > 100 (request queue building up)

**Description**:
Number of requests currently being processed by the API.

**Example**:
```
api_requests_current_active 8
```

**Interpretation**:
- Values consistently near 0: Low traffic
- Values 10-30: Normal load
- Values > 50: High load or slow processing
- Values > 100: Possible bottleneck

---

### api.request.duration_ms

**Type**: Histogram (distribution of values)
**Unit**: milliseconds
**Collection**: Middleware timing
**Normal Range**: 50-2000 ms depending on endpoint
**Alert Threshold**: p95 > 5000 ms (slow requests)

**Description**:
Request processing time distribution. Shows how long requests take to complete.

**Example**:
```
# All requests processed in last interval
api_request_duration_ms_bucket{le="100"} 456
api_request_duration_ms_bucket{le="500"} 890
api_request_duration_ms_bucket{le="1000"} 950
api_request_duration_ms_bucket{le="5000"} 980
api_request_duration_ms_bucket{le="+Inf"} 982
```

**Percentiles** (calculated from histogram):
- p50 (50th percentile): Half of requests finish faster than this
- p95 (95th percentile): 95% of requests finish faster than this
- p99 (99th percentile): 99% of requests finish faster than this

---

### api.requests.error_rate

**Type**: Gauge
**Unit**: percent (0-100)
**Collection**: Status code tracking
**Normal Range**: < 1%
**Alert Threshold**: > 5%

**Description**:
Percentage of API requests that resulted in errors (4xx or 5xx status codes).

**Example**:
```
api_requests_error_rate 0.8
```

**Interpretation**:
- 0-1%: Excellent - normal client/server errors
- 1-5%: Good - acceptable error rate
- 5-10%: Warning - increasing error rate
- > 10%: Critical - high error rate indicates issues

---

## System Metrics

Metrics about the TruthGraph application process.

### system.cpu.percent

**Type**: Gauge
**Unit**: percent (0-100)
**Collection**: psutil CPU measurement
**Normal Range**: 5-40% under load
**Alert Threshold**: > 80%

**Description**:
CPU usage percentage of the TruthGraph application process.

**Example**:
```
system_cpu_percent 25.5
```

**Notes**:
- Measured per-application, not system-wide
- Higher under heavy verification load
- May spike during model inference

---

### system.memory.rss.mb

**Type**: Gauge
**Unit**: megabytes
**Collection**: psutil memory info
**Normal Range**: 500-1500 MB (depends on config)
**Alert Threshold**: > 2000 MB

**Description**:
Resident Set Size (RSS) - actual physical memory used by the application.

**Example**:
```
system_memory_rss_mb 1234.5
```

**Interpretation**:
- < 500 MB: Minimal memory usage (possible issue)
- 500-1000 MB: Lightweight configuration
- 1000-1500 MB: Normal with models loaded
- > 1500 MB: Memory usage increasing
- > 2000 MB: Consider investigation

---

### system.memory.percent

**Type**: Gauge
**Unit**: percent (0-100)
**Collection**: psutil calculation
**Normal Range**: 5-20%
**Alert Threshold**: > 30%

**Description**:
Percentage of total system memory used by the application.

**Example**:
```
system_memory_percent 12.3
```

---

### system.open.file_descriptors

**Type**: Gauge
**Unit**: count
**Collection**: psutil file descriptor count
**Normal Range**: 100-500
**Alert Threshold**: > 1000 (resource leak signal)

**Description**:
Number of open file descriptors (Unix/Linux only).

**Example**:
```
system_open_file_descriptors 256
```

**Note**: Not available on Windows.

---

## Worker Pool Metrics

Metrics about the async task queue and worker pool.

### workers.pool.size

**Type**: Gauge
**Unit**: workers
**Collection**: TaskQueue configuration
**Normal Range**: 5 (default, configurable)
**Alert Threshold**: None (fixed configuration)

**Description**:
Configured size of the worker pool.

**Example**:
```
workers_pool_size 5
```

---

### workers.active.count

**Type**: Gauge
**Unit**: workers
**Collection**: Task processing state
**Normal Range**: 0-5
**Alert Threshold**: None

**Description**:
Number of workers currently processing tasks.

**Example**:
```
workers_active_count 3
```

---

### workers.idle.count

**Type**: Gauge
**Unit**: workers
**Collection**: Task processing state
**Normal Range**: 0-5
**Alert Threshold**: 0 (all workers busy)

**Description**:
Number of idle workers waiting for tasks.

**Example**:
```
workers_idle_count 2
```

**Interpretation**:
- 0 idle: All workers busy (potential bottleneck)
- 1-3 idle: Normal load
- 4-5 idle: Low load

---

### workers.health.status

**Type**: Status
**Unit**: healthy/degraded/unhealthy
**Collection**: Worker heartbeat tracking
**Normal Range**: healthy
**Alert Threshold**: degraded or unhealthy

**Description**:
Overall health status of the worker pool.

**Example**:
```
workers_health_status healthy
```

---

### queue.tasks.pending

**Type**: Gauge
**Unit**: tasks
**Collection**: asyncio.Queue size
**Normal Range**: 0-10
**Alert Threshold**: > 50 (queue backing up)

**Description**:
Number of tasks waiting in the queue for processing.

**Example**:
```
queue_tasks_pending 2
```

**Interpretation**:
- 0: No backlog
- 1-5: Light load
- 5-25: Building up
- > 25: Potential issue

---

### queue.tasks.completed

**Type**: Counter
**Unit**: tasks
**Collection**: TaskMetadata state tracking
**Normal Range**: Increases over time
**Alert Threshold**: None

**Description**:
Total number of successfully completed tasks.

**Example**:
```
queue_tasks_completed 12345
```

---

### queue.tasks.failed

**Type**: Counter
**Unit**: tasks
**Collection**: TaskMetadata state tracking
**Normal Range**: Low (< 5%)
**Alert Threshold**: > 10% of total

**Description**:
Total number of failed tasks.

**Example**:
```
queue_tasks_failed 45
```

**Calculation**:
```
failure_rate = queue.tasks.failed / (queue.tasks.completed + queue.tasks.failed)
```

---

### queue.throughput.tasks_per_second

**Type**: Gauge
**Unit**: tasks/second
**Collection**: Tasks completed / time window
**Normal Range**: 0.1-5 tasks/sec
**Alert Threshold**: < 0.01 (queue stalled)

**Description**:
Current task processing throughput.

**Example**:
```
queue_throughput_tasks_per_second 2.3
```

---

### task.duration_ms

**Type**: Histogram
**Unit**: milliseconds
**Collection**: Task start/end timing
**Normal Range**: 100-10000 ms (varies by task type)
**Alert Threshold**: p95 > 30000 ms

**Description**:
Distribution of task processing times.

**Example**:
```
task_duration_ms_bucket{le="1000"} 234
task_duration_ms_bucket{le="5000"} 456
task_duration_ms_bucket{le="10000"} 489
```

---

### task.error.rate

**Type**: Gauge
**Unit**: percent (0-100)
**Collection**: Failed tasks / total tasks
**Normal Range**: < 1%
**Alert Threshold**: > 5%

**Description**:
Percentage of tasks that fail.

**Example**:
```
task_error_rate 0.4
```

---

## Container Metrics

Metrics about Docker container resource usage.

### container.{service}.cpu.percent

**Type**: Gauge
**Unit**: percent (0-100)
**Collection**: Docker stats API
**Normal Range**: 5-40% under load
**Alert Threshold**: > 80%

**Description**:
CPU usage for a specific container.

**Example**:
```
container_api_cpu_percent 25
container_postgres_cpu_percent 15
```

**Services**:
- `api`: Main API container
- `postgres`: PostgreSQL database
- `frontend`: Frontend application

---

### container.{service}.memory.usage_mb

**Type**: Gauge
**Unit**: megabytes
**Collection**: Docker stats API
**Normal Range**: Varies by service
**Alert Threshold**: > memory limit * 0.9

**Description**:
Memory usage for a specific container.

**Example**:
```
container_api_memory_usage_mb 1200
container_postgres_memory_usage_mb 1500
```

**Typical Values**:
- API: 800-1500 MB
- PostgreSQL: 1500-2000 MB
- Frontend: 100-200 MB

---

### container.{service}.memory.percent

**Type**: Gauge
**Unit**: percent (0-100)
**Collection**: Calculated from usage/limit
**Normal Range**: 20-60%
**Alert Threshold**: > 80%

**Description**:
Memory usage as percentage of container limit.

**Example**:
```
container_api_memory_percent 35
container_postgres_memory_percent 75
```

---

### container.{service}.restart_count

**Type**: Counter
**Unit**: count
**Collection**: Docker container info
**Normal Range**: 0 (no restarts)
**Alert Threshold**: > 0 (unexpected restarts)

**Description**:
Number of times a container has restarted.

**Example**:
```
container_api_restart_count 0
container_postgres_restart_count 1
```

**Interpretation**:
- 0: Container hasn't restarted (good)
- > 0: Container has crashed and restarted (investigate)

---

### container.{service}.uptime_seconds

**Type**: Gauge
**Unit**: seconds
**Collection**: Container start time
**Normal Range**: High (> 3600 for stable systems)
**Alert Threshold**: < 60 (recent restart)

**Description**:
How long the container has been running.

**Example**:
```
container_api_uptime_seconds 86400
container_postgres_uptime_seconds 432000
```

---

## Database Metrics

Metrics about PostgreSQL database health and performance.

### db.connection.pool.active

**Type**: Gauge
**Unit**: connections
**Collection**: SQLAlchemy pool monitoring
**Normal Range**: 1-10
**Alert Threshold**: > 80% of pool size

**Description**:
Number of active database connections.

**Example**:
```
db_connection_pool_active 5
```

---

### db.connection.pool.idle

**Type**: Gauge
**Unit**: connections
**Collection**: SQLAlchemy pool monitoring
**Normal Range**: Pool size - active
**Alert Threshold**: None

**Description**:
Number of idle connections in the pool.

**Example**:
```
db_connection_pool_idle 3
```

---

### db.query.duration_ms

**Type**: Histogram
**Unit**: milliseconds
**Collection**: SQLAlchemy event listeners
**Normal Range**: 5-500 ms (varies by query)
**Alert Threshold**: p95 > 2000 ms

**Description**:
Distribution of database query execution times.

**Example**:
```
db_query_duration_ms_bucket{le="10"} 1234
db_query_duration_ms_bucket{le="100"} 5678
db_query_duration_ms_bucket{le="500"} 8901
```

---

### db.health.status

**Type**: Status
**Unit**: healthy/degraded/unhealthy
**Collection**: Health check query
**Normal Range**: healthy
**Alert Threshold**: degraded or unhealthy

**Description**:
Database connectivity status.

**Example**:
```
db_health_status healthy
```

---

## ML Service Metrics

Metrics about ML model services (embedding and NLI).

### ml.embedding.available

**Type**: Boolean
**Unit**: true/false
**Collection**: Model loading verification
**Normal Range**: true
**Alert Threshold**: false

**Description**:
Whether the embedding model is loaded and available.

**Example**:
```
ml_embedding_available true
```

---

### ml.embedding.duration_ms

**Type**: Histogram
**Unit**: milliseconds
**Collection**: Service timing
**Normal Range**: 50-500 ms
**Alert Threshold**: p95 > 2000 ms

**Description**:
Time to generate embeddings.

**Example**:
```
ml_embedding_duration_ms_bucket{le="100"} 450
ml_embedding_duration_ms_bucket{le="500"} 890
ml_embedding_duration_ms_bucket{le="2000"} 980
```

---

### ml.nli.available

**Type**: Boolean
**Unit**: true/false
**Collection**: Model loading verification
**Normal Range**: true
**Alert Threshold**: false

**Description**:
Whether the NLI model is loaded and available.

**Example**:
```
ml_nli_available true
```

---

### ml.nli.duration_ms

**Type**: Histogram
**Unit**: milliseconds
**Collection**: Service timing
**Normal Range**: 100-1000 ms
**Alert Threshold**: p95 > 3000 ms

**Description**:
Time to perform NLI inference.

**Example**:
```
ml_nli_duration_ms_bucket{le="200"} 234
ml_nli_duration_ms_bucket{le="1000"} 456
ml_nli_duration_ms_bucket{le="3000"} 489
```

---

### ml.cache.hit_rate

**Type**: Gauge
**Unit**: percent (0-100)
**Collection**: hits / (hits + misses)
**Normal Range**: > 70%
**Alert Threshold**: < 50%

**Description**:
Percentage of cache hits for ML model outputs.

**Example**:
```
ml_cache_hit_rate 85
```

**Interpretation**:
- > 80%: Excellent cache efficiency
- 70-80%: Good cache performance
- 50-70%: Acceptable but could improve
- < 50%: Cache not effective

---

## Monitoring System Metrics

Metrics about the monitoring system itself.

### monitoring.metrics.count

**Type**: Gauge
**Unit**: count
**Collection**: Metric store inventory
**Normal Range**: 50-100
**Alert Threshold**: None

**Description**:
Total number of unique metrics being tracked.

**Example**:
```
monitoring_metrics_count 78
```

---

### monitoring.entries.total

**Type**: Gauge
**Unit**: entries
**Collection**: Sum of all metric entries
**Normal Range**: Varies by retention period
**Alert Threshold**: None

**Description**:
Total number of metric data points stored.

**Example**:
```
monitoring_entries_total 28080
```

**Calculation**:
```
entries = number_of_metrics × entries_per_metric
        = 78 × 360 (1 hour at 10s intervals)
```

---

### monitoring.memory.estimated_bytes

**Type**: Gauge
**Unit**: bytes
**Collection**: Store memory estimation
**Normal Range**: < 2,000,000 (< 2 MB)
**Alert Threshold**: > 5,000,000

**Description**:
Estimated memory usage of the entire metric store.

**Example**:
```
monitoring_memory_estimated_bytes 1940000
```

---

## Metric Types Explained

### Counter

A counter is a metric that only increases. It represents the total count of something
since application startup.

**Example**: `api.requests.total` - total requests (always increasing)

**Usage**: Track cumulative events (requests, errors, completed tasks)

### Gauge

A gauge can go up or down. It represents a point-in-time measurement.

**Example**: `workers.active.count` - currently active workers

**Usage**: Track instantaneous values (memory, CPU, queue depth)

### Histogram

A histogram tracks the distribution of values. It shows how values are spread across
ranges.

**Example**: `api.request.duration_ms` - how long requests take

**Useful Statistics**:
- **p50**: Median (middle value)
- **p95**: 95th percentile (95% of values are below this)
- **p99**: 99th percentile (99% of values are below this)

---

## Naming Conventions

Metrics follow Prometheus naming conventions:

- All lowercase with underscores
- Metric names describe the measurement (what, not value)
- Units in name if ambiguous (e.g., `_ms`, `_mb`, `_percent`)
- Labels in curly braces for dimensions

**Examples**:
```
api_requests_total              # Counter: what is counted
container_api_cpu_percent       # Gauge: CPU usage %, service name
task_duration_ms_bucket         # Histogram: duration in ms
```

---

## Performance Baselines

Expected metric values under normal conditions:

| Metric | Healthy | Warning | Critical |
|--------|---------|---------|----------|
| CPU | < 40% | 40-80% | > 80% |
| Memory | < 60% | 60-80% | > 80% |
| API Error Rate | < 1% | 1-5% | > 5% |
| Queue Depth | < 10 | 10-50 | > 50 |
| Task Error Rate | < 1% | 1-5% | > 5% |
| p95 Response Time | < 500ms | 500-2000ms | > 2000ms |

---

## Further Reading

- [Monitoring Guide](./README.md) - How to use monitoring tools
- [Troubleshooting](./troubleshooting.md) - Common issues and fixes
- [Operational Runbooks](./runbooks.md) - Procedures for common operations
