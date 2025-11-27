# Troubleshooting Guide

## Common Issues & Solutions

### Health Check Issues

#### API Connection Refused

**Error**: `ERROR: Could not connect to API at http://localhost:8000`

**Causes**:
- API container not running
- API not listening on expected port
- Network connectivity issue

**Solutions**:

```bash
# 1. Check if containers are running
docker-compose ps

# 2. Start containers if not running
task dev

# 3. Check API logs
task logs:api

# 4. Try connecting directly
curl http://localhost:8000/health
```

---

#### Health Check Timeout

**Error**: `ERROR: Request to http://localhost:8000 timed out after 5 seconds`

**Causes**:
- API is overloaded or hanging
- Network latency
- Detailed health check taking too long

**Solutions**:

```bash
# 1. Increase timeout
python -m cli.health_check --timeout=10

# 2. Check API performance
task health:metrics

# 3. Check active requests
curl http://localhost:8000/api/v1/metrics

# 4. Look at API logs for errors
task logs:api

# 5. If hanging, restart API
task restart
```

---

#### Status Shows "Degraded"

**Status**: `Overall Status: DEGRADED`

**Possible Issues**:
- One or more services not responding
- ML models not loaded
- Database connection issues

**Solutions**:

```bash
# 1. Get detailed status to see which service is degraded
task health:check

# Look at service-specific message in output

# 2. Check specific service health:

# Database
curl http://localhost:8000/api/v1/health/detailed | jq '.services.database'

# Embedding service
curl http://localhost:8000/api/v1/health/detailed | jq '.services.embedding_service'

# NLI service
curl http://localhost:8000/api/v1/health/detailed | jq '.services.nli_service'

# Workers
curl http://localhost:8000/api/v1/health/detailed | jq '.services.workers'

# 3. Check relevant logs
task logs:api      # For API/service issues
task logs:db       # For database issues
```

---

#### Status Shows "Unhealthy"

**Status**: `Overall Status: UNHEALTHY`

**Causes**:
- Critical service is down (usually database)
- API can't reach database or ML services
- Worker pool is unresponsive

**Solutions**:

```bash
# 1. Check container status
docker-compose ps

# 2. Check database connectivity
docker-compose exec api python -c "from sqlalchemy import create_engine; engine = create_engine('postgresql://user:pass@postgres:5432/db'); print('Connected' if engine.connect() else 'Failed')"

# 3. Restart services
task restart

# 4. Check all logs
docker-compose logs

# 5. If still failing, reset and start fresh
task reset
task setup
task dev
```

---

### Metrics Export Issues

#### No Metrics Being Exported

**Error**: Empty metrics or null values

**Causes**:
- Application just started (metrics not collected yet)
- Collectors not running
- Metrics store is empty

**Solutions**:

```bash
# 1. Wait for metrics to be collected (collection interval is 10s)
sleep 15
task health:metrics

# 2. Check if collector is running
curl http://localhost:8000/api/v1/metrics

# 3. Check application logs
task logs:api | grep -i "collection"

# 4. Generate some traffic
curl -X POST http://localhost:8000/api/v1/verify \
  -H "Content-Type: application/json" \
  -d '{"claim": "Test claim", "tenant_id": "default"}'

# Wait a bit then check metrics again
sleep 10
task health:metrics
```

---

#### Prometheus Format Invalid

**Error**: Prometheus scraper rejects metrics format

**Causes**:
- Metric names contain invalid characters
- Labels malformed
- Invalid data types

**Solutions**:

```bash
# 1. Check Prometheus format validity
task health:metrics:prometheus | head -50

# 2. Validate format (manually or with tool)
task health:metrics:prometheus | curl --data-binary @- http://prometheus:9090/api/v1/query

# 3. Check for common issues:
# - Metric names must be alphanumeric + underscore
# - Labels must use double quotes
# - Values must be valid numbers

# 4. Check metric names
curl http://localhost:8000/api/v1/metrics/list
```

---

#### CSV Export Issues

**Problem**: CSV missing data or malformed

**Solutions**:

```bash
# 1. Check raw CSV
task health:metrics:csv | head -20

# 2. Validate CSV format
task health:metrics:csv | python -m csv -

# 3. Check label encoding
task health:metrics:csv | grep "labels"

# 4. Export to file and inspect
task health:metrics:csv > metrics.csv
cat metrics.csv | head -20
```

---

### Worker Status Issues

#### "Watch" Mode Freezing

**Problem**: `worker_status.py --watch` stops updating

**Causes**:
- API connection lost
- Response parsing error
- Rich console issues

**Solutions**:

```bash
# 1. Check API is still running
curl http://localhost:8000/api/v1/metrics/overview

# 2. Try plain text mode (without rich)
python -c "import sys; sys.argv = ['worker_status.py', '--watch']; exec(open('cli/worker_status.py').read())" 2>&1

# 3. Check for exceptions
task logs:api | grep -i worker

# 4. Increase timeout
python -m cli.worker_status --watch --timeout=15

# 5. Restart if hung
docker-compose restart api
```

---

#### "No Active Workers"

**Symptom**: All workers showing as idle, no pending tasks

**Causes**:
- No verification tasks in queue (normal)
- Worker pool crashed
- Task processing completely stopped

**Solutions**:

```bash
# 1. Generate some work
curl -X POST http://localhost:8000/api/v1/verify \
  -H "Content-Type: application/json" \
  -d '{"claim": "The Earth orbits the Sun", "tenant_id": "default"}'

# 2. Watch worker status
task health:workers:watch

# 3. If workers never become active:
# Check logs
task logs:api | grep -i "worker\|task\|error"

# 4. Check worker pool health
curl http://localhost:8000/api/v1/health/detailed | jq '.services.workers'

# 5. Restart workers
task restart
```

---

#### High Failure Rate

**Symptom**: `Task Success Rate: 45% (50 success, 60 failed)`

**Causes**:
- Network or database connectivity issues
- ML model failures
- Timeout issues

**Solutions**:

```bash
# 1. Get recent failed tasks
task health:workers | grep -A 10 "Recent Failed"

# 2. Check logs for error patterns
task logs:api | grep -i "error\|fail\|exception" | tail -20

# 3. Check individual service health
curl http://localhost:8000/api/v1/health/detailed

# 4. Check database
task logs:db | tail -20

# 5. Increase task timeout if needed
# (In application configuration)

# 6. Monitor metrics while generating load
task health:workers:watch &
# ... run verification tasks ...
kill %1
```

---

### Performance Issues

#### High CPU Usage (> 80%)

**Symptom**: `system_cpu_percent: 85`

**Causes**:
- Heavy verification load
- Model inference bottleneck
- Inefficient query
- Metrics collection overhead

**Solutions**:

```bash
# 1. Check what's using CPU
python -m cli.metrics_export --format=json | jq '.metrics | to_entries[] | select(.value.value > 50) | .key'

# 2. Check if it's request processing
curl http://localhost:8000/api/v1/health/detailed | jq '.services.embedding_service'

# 3. Reduce load
# Stop sending verification requests
# Or reduce parallel requests

# 4. Check for slow queries
docker-compose exec postgres psql -U truthgraph -d truthgraph -c "SELECT query, mean_time FROM pg_stat_statements ORDER BY mean_time DESC LIMIT 5;"

# 5. Monitor after changes
task health:metrics | grep cpu
```

---

#### High Memory Usage (> 80%)

**Symptom**: `system_memory_percent: 85`

**Causes**:
- Memory leak in application
- Metrics store growing too large
- Cache not being cleared
- Model memory not released

**Solutions**:

```bash
# 1. Check memory trend
python -m cli.metrics_export --format=json | jq '.metrics | to_entries[] | select(.key | contains("memory")) | {metric: .key, value: .value.value}'

# 2. Check metrics store size
curl http://localhost:8000/api/v1/metrics/list | jq '.total_metrics'

# 3. Check for memory leaks
# Monitor memory over time
while true; do
  echo "Memory: $(python -m cli.health_check --format=json | jq '.system.memory.percent')%"
  sleep 10
done

# 4. If memory keeps growing:
# Restart application
task restart

# 5. Check metrics retention
# Default is 1 hour of metrics
# Can be adjusted in .env or code

# 6. Clear cache if possible
docker-compose exec api python -c "from truthgraph.services.ml.model_cache import ModelCache; ModelCache.get_instance().clear_cache()"
```

---

#### Slow Health Check Response (> 500ms)

**Symptom**: Health checks taking a long time

**Causes**:
- Service checks timing out
- Database query slow
- ML model inference slow
- Network latency

**Solutions**:

```bash
# 1. Check detailed health response time
time curl http://localhost:8000/api/v1/health/detailed

# 2. Get breakdown by service
curl http://localhost:8000/api/v1/health/detailed | jq '.services[] | {service: .status, response_time_ms: .response_time_ms}'

# 3. Find slow service:
# Look at response_time_ms for each service
# Whichever is highest is the bottleneck

# 4. Fix specific service:

# Slow database:
task logs:db | tail -20
# Check for slow queries, indexing issues

# Slow embedding:
curl http://localhost:8000/api/v1/metrics | grep embedding_duration
# May need GPU or model optimization

# Slow NLI:
curl http://localhost:8000/api/v1/metrics | grep nli_duration
# Similar to embedding

# 5. Timeout health checks
# Set individual service timeouts
# (In health_checker.py configuration)
```

---

### Data Issues

#### Metrics Have Gaps

**Problem**: Some metrics missing or null values

**Causes**:
- Collection failed intermittently
- Service was down during collection
- Storage circular buffer overflow

**Solutions**:

```bash
# 1. Check metrics store health
curl http://localhost:8000/api/v1/metrics/list

# 2. Check for collection errors
task logs:api | grep -i "collection\|error"

# 3. Check for service downtime
curl http://localhost:8000/api/v1/health/detailed

# 4. Clear metrics if corrupted
# WARNING: This resets all metrics
# Only do if necessary
docker-compose exec api python -c "from truthgraph.monitoring.metrics_collector import get_metrics_collector; get_metrics_collector().store.clear()"
```

---

#### Metrics Retention Too Short

**Problem**: Can't see historical data beyond 1 hour

**Causes**:
- Default retention is 1 hour
- Metrics circular buffer limited size

**Solutions**:

```bash
# Current retention is 1 hour (3600 seconds)
# To change:

# 1. Set environment variable
export METRICS_RETENTION_SECONDS=86400  # 24 hours

# 2. Restart application
task restart

# 3. Or modify application code
# See truthgraph/monitoring/metrics_collector.py
```

---

### Docker Issues

#### Containers Won't Start

**Error**: `docker-compose up` fails

**Solutions**:

```bash
# 1. Check Docker daemon
docker ps

# 2. Clean and rebuild
task reset
task setup

# 3. Check build logs
docker-compose build api

# 4. Check docker-compose.yml syntax
docker-compose config

# 5. Check port availability
# Port 8000 (API), 5432 (DB), 5000 (Frontend)
netstat -an | grep -E "5000|5432|8000"
```

---

#### Container Keeps Restarting

**Symptom**: `docker-compose ps` shows container restarting every few seconds

**Solutions**:

```bash
# 1. Check logs
docker-compose logs api | tail -50

# 2. Check health check configuration
docker-compose ps api
# Look at STATUS column for error details

# 3. Start container in foreground to see errors
docker-compose up api  # Don't use -d

# 4. Check resource limits
docker stats

# 5. If OOM (Out of Memory):
# Increase memory limit in docker-compose.yml
# Or reduce cache size
```

---

## Getting Help

### Enable Debug Logging

```bash
# Set debug logging
export LOG_LEVEL=DEBUG

task restart
task logs:api
```

### Collect Diagnostic Information

```bash
# Health status
task health:check > health.txt

# Metrics
task health:metrics > metrics.json

# Worker status
task health:workers > workers.txt

# Logs
docker-compose logs > logs.txt

# Container info
docker-compose ps > containers.txt

# Metrics list
curl http://localhost:8000/api/v1/metrics/list > metric_list.json

# System info
python -c "import platform, psutil; print(platform.platform()); print(psutil.virtual_memory()); print(psutil.cpu_percent())"
```

### Check Documentation

- [Monitoring Guide](./README.md) - Overview and quick start
- [Metrics Reference](./metrics_reference.md) - All metrics documented
- [Operational Runbooks](./runbooks.md) - Step-by-step procedures
- [Health Monitoring Spec](../../planning/phases/phase_2/handoffs/v0-6-health-monitoring-handoff.md) - Architecture details

---

## Reporting Issues

When reporting monitoring issues, include:

1. Error message (exact text)
2. Steps to reproduce
3. Output of `task health:check`
4. Output of `task health:workers`
5. Relevant log entries (task logs:api | tail -20)
6. System info (OS, Docker version, available memory/CPU)

---

## Common Alert Thresholds

| Alert | Threshold | Action |
|-------|-----------|--------|
| High CPU | > 80% | Check what's running, reduce load |
| High Memory | > 80% | Restart, check for leaks |
| High Error Rate | > 5% | Check logs, restart if needed |
| Database Down | unhealthy | Restart database container |
| Queue Backing Up | > 50 pending | Increase worker pool or reduce load |
| Task Failures | > 5% | Check error logs, investigate failed tasks |
| Long Response Time | p95 > 2s | Optimize query, check resource usage |

---

## Quick Reference: Common Commands

```bash
# Health checks
task health:check
task health:check:json

# Metrics
task health:metrics
task health:metrics:prometheus
task health:metrics:csv

# Worker status
task health:workers
task health:workers:watch

# Logs
task logs:api
task logs:db

# Restart
task restart

# Reset (destructive)
task reset
task setup
task dev
```
