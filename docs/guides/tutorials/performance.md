# Performance Tuning Guide

**Learning Objectives:**
- Optimize batch sizes for your hardware
- Tune concurrent requests
- Optimize database queries
- Implement model warmup
- Monitor resource usage

## Prerequisites

- TruthGraph running locally
- Understanding of [Advanced Usage](advanced_usage.md)
- Basic understanding of system resources

## Batch Size Optimization

### Evidence Retrieval

Control how much evidence to retrieve:

```python
# Fast verification (1-2 seconds)
result = verify(claim, max_evidence=3)

# Balanced (2-5 seconds) - DEFAULT
result = verify(claim, max_evidence=10)

# Comprehensive (5-15 seconds)
result = verify(claim, max_evidence=25)
```

**Guidelines:**
- **1-5 items**: Quick checks, simple claims
- **10-15 items**: Default, balanced
- **20-50 items**: Complex claims, thorough analysis

**Trade-offs:**
| Evidence Count | Latency | Coverage | Accuracy |
|----------------|---------|----------|----------|
| 3 | Low (~2s) | Limited | Good |
| 10 | Medium (~5s) | Balanced | Better |
| 25 | High (~15s) | Comprehensive | Best |

### Concurrent Requests

Optimize concurrent processing:

```python
"""Tune concurrency for your system."""

import asyncio

# Conservative (safe for rate limits)
results = await verify_batch(claims, max_concurrent=3)  # 3 requests/min

# Balanced (near rate limit)
results = await verify_batch(claims, max_concurrent=4)  # 4 requests/min

# Aggressive (may hit rate limits)
results = await verify_batch(claims, max_concurrent=5)  # 5 requests/min
```

**Rate Limits:**
- `/api/v1/verify`: 5 requests/minute
- `/api/v1/search`: 20 requests/minute
- `/api/v1/embed`: 10 requests/minute

## Database Optimization

### Connection Pooling

Configure PostgreSQL connection pool:

```bash
# In .env file
DATABASE_URL=postgresql://truthgraph:password@postgres:5432/truthgraph?pool_size=20&max_overflow=10
```

**Recommendations:**
- **pool_size**: 10-20 for typical workloads
- **max_overflow**: 5-10 for burst capacity

### Index Optimization

Ensure proper indexes exist:

```bash
# Check index status
task shell:db

# In psql:
\d embeddings  # View indexes

# Verify vector index exists:
# SHOULD SEE: ivfflat index on embedding column
```

### Query Optimization

Monitor slow queries:

```bash
# Enable query logging in PostgreSQL
# Edit postgresql.conf:
log_min_duration_statement = 1000  # Log queries > 1s

# View logs
task logs:db
```

## Model Warmup

### Warmup on Startup

Warmup models before processing:

```bash
# Warmup all ML models
task ml:warmup
```

**In Python:**

```python
"""Warmup models before batch processing."""

import httpx

def warmup_models(base_url: str = "http://localhost:8000"):
    """Warmup ML models with dummy requests."""
    client = httpx.Client(base_url=base_url, timeout=60.0)

    # Warmup embedding model
    client.post("/api/v1/embed", json={"texts": ["warmup"]})

    # Warmup NLI model
    client.post("/api/v1/nli", json={
        "premise": "warmup",
        "hypothesis": "warmup"
    })

    # Warmup search
    client.post("/api/v1/search", json={"query": "warmup"})

    print("Models warmed up")


# Usage
warmup_models()
# Now process actual claims
```

## Resource Monitoring

### CPU and Memory

Monitor resource usage:

```bash
# Docker stats
docker stats truthgraph-api

# Expected resource usage:
# CPU: 50-100% during verification
# Memory: 2-4GB with models loaded
```

### Application Metrics

Check health metrics:

```bash
curl http://localhost:8000/health
```

**Key Metrics:**
```json
{
  "services": {
    "embedding_service": {"latency_ms": 12.3},
    "nli_service": {"latency_ms": 45.7},
    "database": {"latency_ms": 5.2}
  }
}
```

**Healthy Latencies:**
- Embedding: <50ms
- NLI: <100ms
- Database: <20ms

### Custom Monitoring

Implement custom metrics:

```python
"""Custom performance monitoring."""

import time
from dataclasses import dataclass
from typing import List


@dataclass
class PerformanceMetrics:
    """Performance metrics."""
    operation: str
    duration_ms: float
    timestamp: float
    success: bool


class PerformanceMonitor:
    """Monitor performance metrics."""

    def __init__(self):
        self.metrics: List[PerformanceMetrics] = []

    def record(self, operation: str, duration_ms: float, success: bool = True):
        """Record metric."""
        self.metrics.append(PerformanceMetrics(
            operation=operation,
            duration_ms=duration_ms,
            timestamp=time.time(),
            success=success
        ))

    def report(self):
        """Generate performance report."""
        if not self.metrics:
            return "No metrics recorded"

        operations = {}
        for m in self.metrics:
            if m.operation not in operations:
                operations[m.operation] = []
            operations[m.operation].append(m.duration_ms)

        report = []
        for op, durations in operations.items():
            avg = sum(durations) / len(durations)
            report.append(f"{op}: avg={avg:.2f}ms, max={max(durations):.2f}ms")

        return "\n".join(report)


# Usage
monitor = PerformanceMonitor()

start = time.time()
result = verify_claim("...")
duration = (time.time() - start) * 1000
monitor.record("verify", duration)

print(monitor.report())
```

## Optimization Checklist

### Before Production

- [ ] Warmup models on startup
- [ ] Configure database connection pooling
- [ ] Set appropriate batch sizes (max_evidence=10-15)
- [ ] Implement caching (Redis recommended)
- [ ] Monitor resource usage
- [ ] Set up health checks
- [ ] Configure rate limits appropriately
- [ ] Test with production-like load

### Performance Targets

| Metric | Target | Critical |
|--------|--------|----------|
| Single verification | <10s | <30s |
| Embedding latency | <50ms | <200ms |
| NLI latency | <100ms | <500ms |
| Database query | <20ms | <100ms |
| Memory usage | <4GB | <8GB |
| CPU usage | <80% avg | <100% |

## Troubleshooting Performance Issues

### Slow Verifications (>30s)

**Causes:**
- Too many evidence items (max_evidence >25)
- Cold ML models (first request)
- Database connection issues
- Resource constraints

**Solutions:**
```bash
# Reduce evidence count
max_evidence=10

# Warmup models
task ml:warmup

# Check database
task logs:db

# Increase resources
# Docker Desktop → Settings → Resources → Memory: 8GB
```

### High Memory Usage (>6GB)

**Causes:**
- Models loaded in memory
- Large batch processing
- Memory leaks

**Solutions:**
```bash
# Restart API service
task restart

# Reduce batch sizes
max_concurrent=2

# Check for memory leaks
task logs:api | grep "memory"
```

### Slow Database Queries

**Causes:**
- Missing indexes
- Large corpus (>100K items)
- Poor connection pooling

**Solutions:**
```sql
-- Check index usage
SELECT schemaname, tablename, indexname
FROM pg_indexes
WHERE tablename = 'embeddings';

-- Reindex if needed
REINDEX TABLE embeddings;
```

## Benchmarking

### Run Benchmarks

```bash
# Benchmark all components
task ml:benchmark

# Specific benchmarks
task ml:benchmark:embedding
task ml:benchmark:nli
task ml:benchmark:vector
task ml:benchmark:pipeline
```

### Interpret Results

**Embedding Benchmark:**
```
Batch size: 32
Throughput: 1500 texts/sec
Latency: 21.3ms per batch
```

**NLI Benchmark:**
```
Batch size: 8
Throughput: 80 pairs/sec
Latency: 100ms per batch
```

**Pipeline Benchmark:**
```
End-to-end: 5.2s per claim
Evidence retrieval: 1.8s
NLI inference: 2.1s
Verdict aggregation: 0.3s
```

## Next Steps

1. **Production Deployment**: Deploy optimized setup
   - See [Deployment Guide](deployment.md)

2. **Monitoring**: Set up production monitoring
   - See [examples/monitoring_example.py](examples/monitoring_example.py)

## Summary

You've learned:
- Batch size optimization strategies
- Concurrent request tuning
- Database optimization techniques
- Model warmup procedures
- Resource monitoring and troubleshooting

Continue to [Deployment Guide](deployment.md) for production deployment.
