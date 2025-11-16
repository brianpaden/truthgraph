# Troubleshooting Guide

This guide helps you diagnose and resolve common issues with the TruthGraph fact-checking system.

## Quick Reference

| Error Type | Symptoms | Likely Cause | Quick Fix | Detailed Guide |
|------------|----------|--------------|-----------|----------------|
| Model not found | `RuntimeError: Failed to load embedding model` | Model files not downloaded | Run initial setup or check disk space | [Models](./troubleshooting/models.md#model-not-found) |
| Out of memory | Process killed, `OOM`, container restart | Batch size too large or insufficient RAM | Reduce batch sizes in config | [Memory](./troubleshooting/memory.md#out-of-memory-errors) |
| Database connection refused | `Connection refused` on port 5432 | PostgreSQL not running or wrong credentials | Check service: `docker-compose ps postgres` | [Database](./troubleshooting/database.md#connection-refused) |
| Slow verification | >60 seconds per claim | Large corpus, slow model, or no GPU | Enable caching, reduce top_k, optimize batch sizes | [Performance](./troubleshooting/performance.md#slow-verification) |
| API 500 errors | Internal server errors | Service crashed, model loading failed | Check logs: `docker logs truthgraph-api` | [Integration](./troubleshooting/integration.md#api-errors) |
| Container won't start | `Exited (1)` status | Port conflict, missing .env, volume permissions | Check ports and environment variables | [Deployment](./troubleshooting/deployment.md#container-startup-failures) |
| Circuit breaker open | `Circuit breaker open (too many failures)` | Service repeatedly failing health checks | Check service health, restart if needed | [Integration](./troubleshooting/integration.md#circuit-breaker-issues) |
| CUDA out of memory | `CUDA out of memory` | GPU batch size too large | Reduce `batch_size` or use CPU | [Memory](./troubleshooting/memory.md#gpu-memory-issues) |
| Import errors | `ModuleNotFoundError` | Missing dependencies | Reinstall: `pip install -e ".[ml]"` | [Deployment](./troubleshooting/deployment.md#dependency-issues) |
| Validation failed | `INVALID` status with error code | Invalid claim text | Check error code and suggestion in response | [Integration](./troubleshooting/integration.md#validation-errors) |

## Decision Tree

Use this decision tree to navigate to the right troubleshooting guide:

```
Problem with TruthGraph?
│
├─ During startup/deployment?
│  ├─ Models won't load?
│  │  └─ → [Model Loading Issues](./troubleshooting/models.md)
│  ├─ Database won't connect?
│  │  └─ → [Database Issues](./troubleshooting/database.md)
│  ├─ Docker containers won't start?
│  │  └─ → [Deployment Issues](./troubleshooting/deployment.md)
│  └─ Out of memory during startup?
│     └─ → [Memory Issues](./troubleshooting/memory.md)
│
├─ During verification/inference?
│  ├─ Too slow (>60 seconds)?
│  │  └─ → [Performance Issues](./troubleshooting/performance.md)
│  ├─ Out of memory?
│  │  └─ → [Memory Issues](./troubleshooting/memory.md)
│  ├─ Validation errors?
│  │  └─ → [Integration Issues](./troubleshooting/integration.md#validation-errors)
│  └─ Incorrect results?
│     └─ → [Performance Issues](./troubleshooting/performance.md#low-accuracy)
│
├─ API/Integration issues?
│  ├─ Can't connect to API?
│  │  └─ → [Integration Issues](./troubleshooting/integration.md)
│  ├─ Getting 500 errors?
│  │  └─ → [Integration Issues](./troubleshooting/integration.md#api-errors)
│  ├─ Authentication failing?
│  │  └─ → [Integration Issues](./troubleshooting/integration.md#authentication-issues)
│  └─ Rate limiting?
│     └─ → [Integration Issues](./troubleshooting/integration.md#rate-limiting)
│
└─ Production deployment?
   ├─ Scaling issues?
   │  └─ → [Deployment Issues](./troubleshooting/deployment.md#scaling)
   ├─ Resource limits?
   │  └─ → [Memory Issues](./troubleshooting/memory.md)
   └─ Multi-container coordination?
      └─ → [Deployment Issues](./troubleshooting/deployment.md)
```

## Common Troubleshooting Steps

### 1. Check System Status

```bash
# Check Docker containers
docker-compose ps

# Check container logs
docker logs truthgraph-api
docker logs truthgraph-postgres

# Check API health
curl http://localhost:8000/health
curl http://localhost:8000/health/detailed
```

### 2. Verify Configuration

```bash
# Check environment variables
cat .env

# Verify database URL format
echo $DATABASE_URL
# Should be: postgresql+psycopg://user:password@postgres:5432/truthgraph

# Check model cache location
ls -lh ./.volumes/models/
```

### 3. Check Resource Usage

```bash
# Check memory usage
docker stats

# Check disk space (models need ~1GB)
df -h

# Check process memory inside container
docker exec truthgraph-api ps aux
```

### 4. Enable Debug Logging

Edit `.env`:
```bash
LOG_LEVEL=DEBUG
```

Then restart:
```bash
docker-compose restart api
```

### 5. Review Recent Logs

```bash
# Last 100 lines
docker logs --tail 100 truthgraph-api

# Follow logs in real-time
docker logs -f truthgraph-api

# Filter for errors
docker logs truthgraph-api 2>&1 | grep -i error
```

## Getting Help

### Information to Collect

When asking for help, include:

1. **System Information**:
   - OS and version
   - Docker version: `docker --version`
   - Docker Compose version: `docker-compose --version`
   - Available RAM: `free -h` (Linux) or `vm_stat` (Mac)

2. **TruthGraph Configuration**:
   - Version/commit: `git rev-parse HEAD`
   - Environment variables (sanitized, no passwords)
   - Docker Compose output: `docker-compose ps`

3. **Error Details**:
   - Full error message
   - Stack trace from logs
   - Steps to reproduce
   - When it started happening

4. **Logs**:
   - API logs: `docker logs truthgraph-api > api-logs.txt`
   - Database logs: `docker logs truthgraph-postgres > db-logs.txt`
   - Resource stats: `docker stats --no-stream > stats.txt`

### Where to Get Help

- **GitHub Issues**: [github.com/your-org/truthgraph/issues](https://github.com)
- **Documentation**: [Full documentation](../README.md)
- **FAQ**: [Frequently Asked Questions](./faq.md)

## Detailed Troubleshooting Guides

- **[Model Loading Issues](./troubleshooting/models.md)** - Model download failures, cache problems, disk space
- **[Performance Issues](./troubleshooting/performance.md)** - Slow inference, throughput optimization, accuracy
- **[Database Issues](./troubleshooting/database.md)** - Connection problems, query timeouts, pgvector setup
- **[Memory Issues](./troubleshooting/memory.md)** - OOM errors, memory leaks, GPU memory management
- **[Integration Issues](./troubleshooting/integration.md)** - API errors, validation, authentication, rate limiting
- **[Deployment Issues](./troubleshooting/deployment.md)** - Docker problems, scaling, production configuration

## Prevention Best Practices

### 1. Resource Planning

- **Minimum**: 4GB RAM, 10GB disk space
- **Recommended**: 8GB RAM, 20GB disk space, GPU with 4GB VRAM
- **Production**: 16GB RAM, 50GB disk space, GPU with 8GB VRAM

### 2. Configuration Management

- Use `.env.example` as template
- Version control your `.env.local` (without secrets)
- Document custom configuration changes
- Test configuration changes in development first

### 3. Monitoring

- Set up health check monitoring
- Monitor memory usage trends
- Track verification latency
- Alert on error rate increases

### 4. Regular Maintenance

- Update models when new versions release
- Clean up old verification results periodically
- Monitor and vacuum PostgreSQL database
- Review and rotate logs

### 5. Testing

- Test with representative claims
- Benchmark performance after configuration changes
- Validate accuracy on known test cases
- Load test before production deployment

## Next Steps

- Browse the **[FAQ](./faq.md)** for quick answers to common questions
- Review **detailed guides** for specific issue types
- Set up **monitoring** to catch issues early
- Join the community for support and best practices
