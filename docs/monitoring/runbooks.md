# Operational Runbooks

Step-by-step procedures for common operational tasks.

## Table of Contents

1. [Daily Health Checks](#daily-health-checks)
2. [Monitoring Setup](#monitoring-setup)
3. [Responding to Alerts](#responding-to-alerts)
4. [Performance Optimization](#performance-optimization)
5. [Backup & Recovery](#backup--recovery)
6. [Capacity Planning](#capacity-planning)

---

## Daily Health Checks

### Quick Morning Check

**Objective**: Verify system is operational and healthy

**Time**: 2-3 minutes

**Steps**:

```bash
# 1. Start development environment if not running
task dev

# Wait for containers to be ready (30 seconds)
sleep 30

# 2. Check overall health
task health:check

# Expected output: HEALTHY status for all services

# 3. Check worker status
task health:workers

# Expected output:
# - Active Workers: 0 (no pending tasks is normal)
# - Idle Workers: 5 (all available)
# - Task Success Rate: > 95%

# 4. Review system metrics
task health:metrics | jq '.metrics | to_entries[] | select(.value.value > 70) | {metric: .key, value: .value.value}'

# Expected: No metrics > 70% (CPU/memory)

# 5. If everything is green, system is healthy
echo "✓ System health check complete"
```

**If Issues Found**:

See [Troubleshooting Guide](./troubleshooting.md) for solutions.

---

### Detailed Weekly Check

**Objective**: Review system performance trends and capacity

**Time**: 15-20 minutes

**Steps**:

```bash
# 1. Export week's metrics
task health:metrics > weekly_metrics.json

# 2. Analyze metrics
python << 'EOF'
import json

with open('weekly_metrics.json') as f:
    data = json.load(f)

metrics = data.get('metrics', {})

# Calculate averages and peaks
cpu_values = [m['value'] for k, m in metrics.items() if 'cpu' in k and isinstance(m, dict) and 'value' in m]
memory_values = [m['value'] for k, m in metrics.items() if 'memory' in k and isinstance(m, dict) and 'value' in m]

if cpu_values:
    print(f"CPU Usage: avg={sum(cpu_values)/len(cpu_values):.1f}%, max={max(cpu_values):.1f}%")
if memory_values:
    print(f"Memory Usage: avg={sum(memory_values)/len(memory_values):.1f}%, max={max(memory_values):.1f}%")

# Check error rates
error_rate = [m['value'] for k, m in metrics.items() if k == 'api_requests_error_rate']
if error_rate:
    print(f"Error Rate: {error_rate[0]:.2f}%")

# Check worker performance
task_rate = [m['value'] for k, m in metrics.items() if k == 'queue_throughput_tasks_per_second']
if task_rate:
    print(f"Task Throughput: {task_rate[0]:.2f} tasks/sec")
EOF

# 3. Generate report
cat > weekly_report.md << 'EOF'
# Weekly Health Report

## Summary
- Date: $(date)
- Status: [HEALTHY|DEGRADED|UNHEALTHY]

## Metrics
- CPU: [average]% (peak: [peak]%)
- Memory: [average]% (peak: [peak]%)
- Error Rate: [rate]%
- Task Throughput: [rate] tasks/sec
- Worker Success Rate: [rate]%

## Alerts
- [List any alerts or issues]

## Recommendations
- [Performance improvements]
- [Capacity planning notes]
EOF

echo "✓ Weekly report generated"
```

---

## Monitoring Setup

### Initial Monitoring Configuration

**Objective**: Configure monitoring for a new deployment

**Time**: 10-15 minutes

**Steps**:

```bash
# 1. Start fresh environment
task setup
task dev

# 2. Generate initial traffic to warm up metrics
echo "Generating initial traffic..."
for i in {1..10}; do
    curl -s -X POST http://localhost:8000/api/v1/verify \
      -H "Content-Type: application/json" \
      -d "{\"claim\": \"Test claim $i\", \"tenant_id\": \"default\"}" > /dev/null
done

# 3. Wait for metrics collection
sleep 20

# 4. Verify metrics are being collected
task health:metrics | jq '.metrics | length'
# Should show > 50 metrics

# 5. Set baseline thresholds
# Edit .env or environment variables:
export ALERT_CPU_PERCENT=80
export ALERT_MEMORY_PERCENT=80
export ALERT_REQUEST_ERROR_RATE=5
export ALERT_TASK_FAILURE_RATE=5

# 6. Export initial metrics snapshot
task health:metrics > baseline_metrics.json

# 7. Verify health check endpoint performance
time curl -s http://localhost:8000/api/v1/health/detailed > /dev/null
# Should be < 200ms

echo "✓ Monitoring configured and baseline established"
```

---

### Configure Prometheus Integration

**Objective**: Enable Prometheus metrics scraping

**Prerequisites**: Prometheus instance running

**Steps**:

```bash
# 1. Add TruthGraph to Prometheus scrape config
cat >> /etc/prometheus/prometheus.yml << 'EOF'
  - job_name: 'truthgraph'
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: '/api/v1/metrics'
    scrape_interval: 10s
    scrape_timeout: 5s
EOF

# 2. Restart Prometheus
sudo systemctl restart prometheus

# 3. Verify metrics appear in Prometheus
# Visit http://localhost:9090
# Search for: api_requests_total

# 4. Test query
curl -s 'http://localhost:9090/api/v1/query?query=api_requests_total'

echo "✓ Prometheus integration configured"
```

---

## Responding to Alerts

### High CPU Usage Alert

**Trigger**: CPU > 80% for > 5 minutes

**Response Time**: < 5 minutes

**Steps**:

```bash
# 1. Acknowledge alert
echo "$(date): Responding to high CPU alert"

# 2. Check current CPU
task health:check | grep -i cpu
# or
python -m cli.health_check --format=json | jq '.process.cpu_percent'

# 3. Identify CPU consumers
task health:metrics | jq '.metrics | to_entries[] | select(.value.value > 70) | {metric: .key, value: .value.value}' | head -10

# 4. Reduce load
# Option A: Stop sending verification requests
# Option B: Reduce parallel requests
# Option C: Scale up resources

# 5. Monitor CPU after changes
watch -n 2 'python -m cli.health_check --format=json | jq ".process.cpu_percent"'

# 6. Once resolved (< 60%), document in log
echo "High CPU resolved at $(date)" >> /var/log/truthgraph-alerts.log

# 7. Post-mortem
# - What caused the spike?
# - How can it be prevented?
# - Need to scale resources?
```

---

### High Memory Usage Alert

**Trigger**: Memory > 80% for > 5 minutes

**Response Time**: < 10 minutes

**Steps**:

```bash
# 1. Check current memory
task health:check | grep -i memory

# 2. Monitor memory trend
python << 'EOF'
import asyncio
from cli.health_check import check_health
import json

async def monitor_memory():
    for i in range(5):
        output, _ = await check_health(format_type='json')
        data = json.loads(output)
        memory = data['process']['memory_percent']
        print(f"{i}: Memory {memory}%")
        await asyncio.sleep(5)

asyncio.run(monitor_memory())
EOF

# 3. If memory still growing -> memory leak
# Check memory by component
curl http://localhost:8000/api/v1/health/detailed | jq '.process'

# 4. Check for memory leaks
task logs:api | grep -i "memory\|leak\|gc"

# 5. Emergency: Restart application
task restart

# 6. Monitor after restart
task health:workers:watch &
# ... run some verification tasks ...
kill %1

# 7. If problem persists
# - Scale up memory in docker-compose.yml
# - Check for actual memory leak in code
# - Profile application: task ml:profile
```

---

### Database Down Alert

**Trigger**: Database health = unhealthy

**Response Time**: < 2 minutes

**Steps**:

```bash
# 1. Check database status
docker-compose ps postgres

# Expected status: Up

# 2. If down, start it
docker-compose up -d postgres

# 3. If still down, check logs
task logs:db | tail -50

# 4. Try connecting
docker-compose exec postgres pg_isready

# 5. If connection refused, restart
docker-compose restart postgres

# 6. Verify connectivity
curl http://localhost:8000/api/v1/health/detailed | jq '.services.database'

# 7. If persistent issues
# - Check disk space: docker system df
# - Check postgres config: docker-compose exec postgres psql -U postgres -c "SHOW all;"
# - Reset database: task reset (WARNING: destructive)
```

---

### Task Failure Rate High

**Trigger**: Task failure rate > 5% for > 10 tasks

**Response Time**: < 10 minutes

**Steps**:

```bash
# 1. Check recent failures
task health:workers | grep -A 10 "Recent Failed Tasks"

# 2. Get detailed failure analysis
python << 'EOF'
import asyncio
from cli.metrics_export import fetch_metrics
import json

async def analyze_failures():
    data = await fetch_metrics()
    workers = data.get('workers', {})

    print(f"Total tasks: {workers.get('total_tasks_lifetime', 0)}")
    print(f"Failed tasks: {workers.get('failed_tasks', 0)}")
    print(f"Success rate: {workers.get('task_success_rate_percent', 0):.1f}%")
    print(f"Average duration: {workers.get('average_task_duration_ms', 0)}ms")

asyncio.run(analyze_failures())
EOF

# 3. Check logs for error pattern
task logs:api | grep -i "error\|fail\|exception" | tail -20

# 4. Identify failure cause
# Common causes:
# - Database connection timeout
# - ML service unavailable
# - Network timeout
# - Task timeout

# 5. Fix by service:
# Database: task restart
# ML Services: Check model loading, see logs
# Network: Check connectivity
# Timeout: Increase timeout, optimize task

# 6. Retest
# Generate new tasks and monitor
curl -X POST http://localhost:8000/api/v1/verify \
  -H "Content-Type: application/json" \
  -d '{"claim": "Test claim", "tenant_id": "default"}'

task health:workers:watch &
sleep 30
kill %1

# 7. Document issue
echo "High failure rate - Cause: [cause] - Fixed: [how]" >> /var/log/truthgraph-incidents.log
```

---

## Performance Optimization

### Optimize for High Throughput

**Objective**: Handle 100+ requests/second

**Time**: 1-2 hours

**Steps**:

```bash
# 1. Establish baseline
task health:workers:watch &
BASELINE_THROUGHPUT=$(python -m cli.metrics_export --format=json | jq '.metrics.queue_throughput_tasks_per_second.value')
echo "Baseline throughput: $BASELINE_THROUGHPUT tasks/sec"
kill %1

# 2. Increase worker pool
# Edit truthgraph/main.py or docker-compose.yml
# Increase WORKER_POOL_SIZE from 5 to 10-20

task restart
sleep 20

# 3. Generate load test
python << 'EOF'
import asyncio
import httpx

async def load_test():
    """Generate 100 concurrent requests"""
    async with httpx.AsyncClient(base_url='http://localhost:8000') as client:
        tasks = [
            client.post(
                '/api/v1/verify',
                json={'claim': f'Test claim {i}', 'tenant_id': 'default'}
            )
            for i in range(100)
        ]
        responses = await asyncio.gather(*tasks, return_exceptions=True)
        return len([r for r in responses if not isinstance(r, Exception)])

success = asyncio.run(load_test())
print(f"✓ {success}/100 requests succeeded")
EOF

# 4. Monitor during load
task health:workers:watch &
task health:metrics | jq '.metrics | to_entries[] | select(.key | contains("error")) | {metric: .key, value: .value.value}'
kill %1

# 5. Analyze results
NEW_THROUGHPUT=$(python -m cli.metrics_export --format=json | jq '.metrics.queue_throughput_tasks_per_second.value')
IMPROVEMENT=$((($NEW_THROUGHPUT - $BASELINE_THROUGHPUT) / $BASELINE_THROUGHPUT * 100))
echo "Throughput improved: $IMPROVEMENT%"

# 6. Fine-tune if needed
# - Batch size
# - Worker timeout
# - Database pool size
# - Cache settings

# 7. Document configuration
cat > PERFORMANCE_TUNING.md << 'EOF'
# Performance Tuning Results

## Configuration
- Worker Pool Size: 10
- Load Test: 100 concurrent requests
- Result: [throughput] tasks/sec

## Recommendations
- [Further optimizations]
EOF
```

---

### Reduce Memory Usage

**Objective**: Run on smaller instances (< 2GB memory)

**Time**: 30-60 minutes

**Steps**:

```bash
# 1. Establish baseline memory
task health:check --format=json | jq '.process.memory_percent'
# Note baseline percentage

# 2. Identify memory consumers
python -c "import sys; print(f'Python executable: {sys.executable}')"

# 3. Reduce model cache size
# Edit truthgraph/services/ml/model_cache.py
# Reduce cache TTL or size

# 4. Reduce metrics retention
export METRICS_RETENTION_SECONDS=1800  # 30 minutes instead of 1 hour

# 5. Reduce connection pool size
# Edit sqlalchemy configuration
# Set pool_size to 5-10 instead of 20

# 6. Restart and monitor
task restart
sleep 20

# 7. Check memory after changes
task health:check --format=json | jq '.process.memory_percent'

# 8. If still high, restart with memory limit
docker-compose up -d --memory 1g api

# 9. Test functionality
curl -X POST http://localhost:8000/api/v1/verify \
  -H "Content-Type: application/json" \
  -d '{"claim": "Test", "tenant_id": "default"}'

# 10. Document changes
echo "Memory optimization: Changed [X] to [Y], saved Z%"
```

---

### Reduce Response Time

**Objective**: Get average response time < 500ms

**Time**: 1-2 hours

**Steps**:

```bash
# 1. Establish baseline
task health:metrics | jq '.metrics."api.request.duration_ms" | values'

# 2. Identify slow endpoints
curl http://localhost:8000/api/v1/metrics | grep request_duration

# 3. Profile slow endpoint
python -m cProfile -s cumulative -o profile.stats \
  -c "$(cat << 'EOF'
import asyncio
from truthgraph.api.main import app
from fastapi.testclient import TestClient

client = TestClient(app)
for i in range(100):
    client.post('/api/v1/verify', json={'claim': 'test', 'tenant_id': 'default'})
EOF
)"

# 4. Analyze profile
python -c "import pstats; p = pstats.Stats('profile.stats'); p.sort_stats('cumulative').print_stats(20)"

# 5. Optimize bottleneck
# Common optimizations:
# - Add database indexes
# - Cache repeated queries
# - Optimize ML model inference
# - Reduce verification depth

# 6. Re-test after optimization
task health:metrics | jq '.metrics."api.request.duration_ms" | values'

# 7. Calculate improvement
# (baseline - new) / baseline * 100 = % improvement

# 8. Document optimization
echo "Optimized [endpoint]: [baseline]ms → [new]ms (-X%)"
```

---

## Backup & Recovery

### Daily Backup

**Objective**: Protect against data loss

**Time**: 5 minutes

**Steps**:

```bash
# 1. Backup database
docker-compose exec postgres pg_dump -U truthgraph truthgraph > backups/db_$(date +%Y%m%d_%H%M%S).sql

# 2. Backup metrics (optional)
task health:metrics > backups/metrics_$(date +%Y%m%d_%H%M%S).json

# 3. Compress backups
gzip backups/db_*.sql

# 4. Upload to remote storage
# aws s3 cp backups/ s3://truthgraph-backups/

# 5. Verify backup
ls -lh backups/ | head -10

echo "✓ Daily backup complete"
```

---

### Restore from Backup

**Objective**: Recover from database loss

**Time**: 5-10 minutes

**Steps**:

```bash
# 1. Stop application
task down

# 2. Restore database
docker-compose up -d postgres
sleep 5

gunzip < backups/db_BACKUP_FILE.sql.gz | docker-compose exec -T postgres psql -U truthgraph truthgraph

# 3. Verify data restored
docker-compose exec postgres psql -U truthgraph truthgraph -c "SELECT COUNT(*) FROM claims;"

# 4. Start application
task dev

# 5. Verify health
sleep 20
task health:check

echo "✓ Database restored from backup"
```

---

## Capacity Planning

### Monthly Capacity Review

**Objective**: Plan for growth and scaling

**Time**: 30 minutes

**Steps**:

```bash
# 1. Collect metrics over month
task health:metrics > monthly_metrics.json

# 2. Calculate growth
python << 'EOF'
import json

with open('monthly_metrics.json') as f:
    current = json.load(f)

with open('last_months_metrics.json') as f:
    previous = json.load(f)

# Compare key metrics
current_requests = current['metrics'].get('api.requests.total', {}).get('value', 0)
previous_requests = previous['metrics'].get('api.requests.total', {}).get('value', 0)

growth = ((current_requests - previous_requests) / previous_requests * 100) if previous_requests else 0
print(f"Request growth: {growth:.1f}%")

# Project forward
annual_projection = growth * 12
print(f"Projected annual growth: {annual_projection:.0f}%")
EOF

# 3. Check resource headroom
docker stats --no-stream | grep api

# 4. Determine if scaling needed
# If growth > 50% month-on-month:
#   -> Plan for larger instance
#   -> Add additional API instances
#   -> Scale database

# 5. Create capacity plan
cat > CAPACITY_PLAN.md << 'EOF'
# Capacity Plan

## Current Usage
- Requests/month: [X]
- Avg response time: [X]ms
- Peak memory: [X]%

## Growth Trend
- Monthly growth: [X]%
- Projected usage (6 months): [X]

## Recommendations
- [Scale to X workers]
- [Increase memory to X GB]
- [Add database replication]

## Timeline
- Immediate: [changes]
- 3 months: [changes]
- 6 months: [changes]
EOF

echo "✓ Capacity review complete"
```

---

## Quick Reference: Response Times

| Issue | Response Time | Escalation |
|-------|---------------|------------|
| Health check fails | < 2 min | Page on-call engineer |
| CPU > 80% | < 5 min | Monitor, optimize, scale if needed |
| Memory > 80% | < 10 min | Restart, investigate leaks |
| Task failure > 5% | < 10 min | Check logs, restart services |
| Database down | < 2 min | Restart, restore from backup if needed |
| Slow response time | < 15 min | Profile, optimize, scale if needed |
| Disk full | < 5 min | Clean up, expand storage |

---

## Escalation Procedures

### Level 1: Automatic Recovery (No Human Action)

Examples:
- Container restart fails -> alerting system tries again
- Metrics collection fails -> retries on next interval
- Single request times out -> automatic retry

### Level 2: Manual Investigation (5-15 minutes)

Examples:
- High CPU for 5+ minutes
- Error rate > 5% for 10+ minutes
- Memory growing steadily

**Action**: Engineer checks system, makes adjustments

### Level 3: Incident Response (15-60 minutes)

Examples:
- Database completely unavailable
- All services down
- Data corruption detected

**Action**: Multiple engineers, potential restoration from backup

### Level 4: Post-Incident (After Recovery)

**Action**: Root cause analysis, process improvements, documentation

