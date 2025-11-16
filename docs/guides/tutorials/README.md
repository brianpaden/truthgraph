# TruthGraph Usage Examples & Tutorials

Comprehensive tutorials and production-ready code examples for the TruthGraph fact-checking system.

## Overview

This directory contains step-by-step tutorials and working code examples to help you:
- Get started with TruthGraph quickly
- Integrate TruthGraph into your applications
- Optimize performance for production
- Deploy to production environments

## Tutorials

### 1. Getting Started (433 lines)
**File:** [getting_started.md](getting_started.md)

Initial setup and first verification. Perfect for new users.

**Topics:**
- Docker setup with Task runner
- Database initialization
- Loading sample evidence
- First claim verification
- Health checking
- Common troubleshooting

**Time:** 30 minutes

---

### 2. Basic Usage (606 lines)
**File:** [basic_usage.md](basic_usage.md)

Common verification patterns and parameter tuning.

**Topics:**
- Single claim verification
- Interpreting verdicts and confidence scores
- Evidence analysis
- Search modes (hybrid, vector, keyword)
- Adjusting parameters
- Rate limit handling
- Error handling

**Time:** 45 minutes

---

### 3. Integration Guide (781 lines)
**File:** [integration.md](integration.md)

Integrate TruthGraph into Python and JavaScript applications.

**Topics:**
- Python client (sync and async)
- JavaScript/Node.js client
- React integration hooks
- Error handling patterns
- Caching strategies
- Health monitoring

**Time:** 1 hour

---

### 4. Advanced Usage (720 lines)
**File:** [advanced_usage.md](advanced_usage.md)

Advanced patterns for production applications.

**Topics:**
- Batch processing strategies
- Queue-based processing
- Custom configuration
- Evidence corpus management
- Advanced caching (Redis, file-based)
- Performance monitoring

**Time:** 1.5 hours

---

### 5. Performance Tuning (401 lines)
**File:** [performance.md](performance.md)

Optimize TruthGraph for speed and throughput.

**Topics:**
- Batch size optimization
- Concurrent request tuning
- Database optimization
- Model warmup
- Resource monitoring
- Benchmarking

**Time:** 45 minutes

---

### 6. Deployment Guide (598 lines)
**File:** [deployment.md](deployment.md)

Production deployment walkthrough.

**Topics:**
- Production environment configuration
- Docker Compose production setup
- SSL/TLS with Nginx
- Monitoring with Prometheus/Grafana
- Backup strategies
- Scaling and maintenance

**Time:** 2 hours

---

## Code Examples

All examples are production-ready with comprehensive error handling, logging, and documentation.

### 1. Simple Verification (211 lines)
**File:** [examples/simple_verification.py](examples/simple_verification.py)

Basic claim verification with error handling.

**Features:**
- Single claim verification
- Rate limit awareness
- Formatted output
- Error handling

**Usage:**
```bash
python examples/simple_verification.py
```

---

### 2. Batch Verification (374 lines)
**File:** [examples/batch_verification.py](examples/batch_verification.py)

Efficient batch processing with progress tracking.

**Features:**
- Sequential and concurrent batch processing
- Progress bars (tqdm)
- Performance metrics
- Comprehensive summary reports

**Usage:**
```bash
pip install httpx tqdm
python examples/batch_verification.py
```

---

### 3. API Integration (472 lines)
**File:** [examples/api_integration.py](examples/api_integration.py)

Production-ready TruthGraph client.

**Features:**
- Automatic retry with exponential backoff
- Rate limit management
- Health monitoring
- Caching support
- Comprehensive logging

**Usage:**
```python
from api_integration import TruthGraphClient

client = TruthGraphClient()
result = client.verify("The Earth is round")
print(result['verdict'])
```

---

### 4. Async Verification (257 lines)
**File:** [examples/async_verification.py](examples/async_verification.py)

High-performance async verification.

**Features:**
- Async/await patterns
- Concurrent batch processing
- Semaphore-based concurrency control
- Rate limit awareness

**Usage:**
```bash
python examples/async_verification.py
```

---

### 5. Custom Configuration (337 lines)
**File:** [examples/custom_config.py](examples/custom_config.py)

Multiple configuration patterns.

**Features:**
- Environment variable configuration
- YAML/JSON file configuration
- Multi-environment setups (dev, staging, prod)
- Configuration validation

**Usage:**
```bash
pip install httpx pyyaml python-dotenv
python examples/custom_config.py
```

---

### 6. Monitoring Example (415 lines)
**File:** [examples/monitoring_example.py](examples/monitoring_example.py)

Comprehensive health monitoring.

**Features:**
- System health checks
- Performance metrics collection
- Rate limit monitoring
- Alerting on degradation
- Metrics export (JSON, CSV)

**Usage:**
```bash
python examples/monitoring_example.py
```

---

## Quick Start

1. **Prerequisites:**
   ```bash
   # Install Python dependencies
   pip install httpx

   # Optional dependencies
   pip install tqdm pyyaml python-dotenv
   ```

2. **Start TruthGraph:**
   ```bash
   task setup  # First time only
   task dev    # Start services
   ```

3. **Run examples:**
   ```bash
   # Simple verification
   python docs/guides/tutorials/examples/simple_verification.py

   # Batch processing
   python docs/guides/tutorials/examples/batch_verification.py

   # Monitoring
   python docs/guides/tutorials/examples/monitoring_example.py
   ```

## Learning Path

**For New Users:**
1. [Getting Started](getting_started.md) - Setup and first verification
2. [Basic Usage](basic_usage.md) - Common patterns
3. [Simple Verification Example](examples/simple_verification.py) - Working code

**For Integration:**
1. [Integration Guide](integration.md) - Client libraries
2. [API Integration Example](examples/api_integration.py) - Production client
3. [Async Verification Example](examples/async_verification.py) - High performance

**For Production:**
1. [Advanced Usage](advanced_usage.md) - Advanced patterns
2. [Performance Tuning](performance.md) - Optimization
3. [Deployment Guide](deployment.md) - Production setup
4. [Monitoring Example](examples/monitoring_example.py) - Health monitoring

## File Statistics

| File | Type | Lines | Description |
|------|------|-------|-------------|
| getting_started.md | Tutorial | 433 | Initial setup guide |
| basic_usage.md | Tutorial | 606 | Common usage patterns |
| integration.md | Tutorial | 781 | Integration guide |
| advanced_usage.md | Tutorial | 720 | Advanced patterns |
| performance.md | Tutorial | 401 | Performance tuning |
| deployment.md | Tutorial | 598 | Deployment guide |
| simple_verification.py | Example | 211 | Basic verification |
| batch_verification.py | Example | 374 | Batch processing |
| api_integration.py | Example | 472 | Production client |
| async_verification.py | Example | 257 | Async patterns |
| custom_config.py | Example | 337 | Configuration |
| monitoring_example.py | Example | 415 | Health monitoring |
| **TOTAL** | | **5,605** | |

## Additional Resources

- **API Documentation:** [docs/api/README.md](../../api/README.md)
- **Troubleshooting:** [docs/guides/troubleshooting.md](../troubleshooting.md)
- **FAQ:** [docs/guides/faq.md](../faq.md)
- **Rate Limiting:** [docs/RATE_LIMITING.md](../../RATE_LIMITING.md)

## Contributing

Found an issue or have a suggestion? Please:
1. Check existing [issues](https://github.com/yourusername/truthgraph/issues)
2. Open a new issue with details
3. Submit a pull request with improvements

## License

MIT License - See [LICENSE](../../../LICENSE) for details

---

**Last Updated:** November 2025
**TruthGraph Version:** 2.0.0
**Feature:** 5.3 - Usage Examples & Tutorials
