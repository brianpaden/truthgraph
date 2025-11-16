# Frequently Asked Questions (FAQ)

Common questions about TruthGraph fact-checking system.

## Table of Contents

- [General Questions](#general-questions)
- [Installation & Setup](#installation--setup)
- [Performance & Accuracy](#performance--accuracy)
- [Models & ML](#models--ml)
- [Deployment & Scaling](#deployment--scaling)
- [Development & Integration](#development--integration)
- [Troubleshooting](#troubleshooting)

---

## General Questions

### What is TruthGraph?

TruthGraph is a local-first fact-checking system that uses machine learning (embeddings + natural language inference) to verify claims against a corpus of evidence. It's designed to run entirely on your infrastructure without requiring external API calls.

### What hardware do I need?

**Minimum**:
- CPU: 4 cores
- RAM: 4GB
- Disk: 10GB free space
- OS: Linux, macOS, or Windows (with WSL2)

**Recommended**:
- CPU: 8 cores
- RAM: 8GB
- Disk: 20GB free space
- GPU: NVIDIA GPU with 4GB VRAM (optional but significantly faster)

**Production**:
- CPU: 16 cores
- RAM: 16GB
- Disk: 50GB free space
- GPU: NVIDIA GPU with 8GB VRAM

### Does TruthGraph require a GPU?

No, TruthGraph works on CPU-only systems. However, GPU acceleration (CUDA) provides:
- **5-10x faster** embedding generation
- **3-5x faster** NLI inference
- Better throughput for batch processing

### How accurate is TruthGraph?

Accuracy varies by claim category and evidence quality:

- **Overall**: ~70-75% on diverse test claims
- **Scientific claims**: ~81% (well-documented domains)
- **Political claims**: ~73% (more subjective)
- **Historical facts**: ~85% (well-established evidence)

Accuracy depends on:
- Quality and coverage of evidence corpus
- Claim complexity and ambiguity
- Model configuration

### Is TruthGraph production-ready?

TruthGraph v0 is a **research prototype** suitable for:
- Academic research
- Internal tools and experimentation
- Proof-of-concept projects
- Development and testing

For production use, consider:
- Thorough testing on your domain
- Custom model fine-tuning
- Monitoring and alerting setup
- Scaling and redundancy planning

---

## Installation & Setup

### How do I install TruthGraph?

**Docker (recommended)**:
```bash
git clone https://github.com/your-org/truthgraph.git
cd truthgraph
cp .env.example .env
docker-compose up
```

**Local installation**:
```bash
# Requires Python 3.12+
pip install -e ".[ml]"
# Start PostgreSQL separately
# Run alembic migrations
alembic upgrade head
# Start API
uvicorn truthgraph.main:app
```

See [Installation Guide](../deployment/README.md) for details.

### How long does first startup take?

First startup downloads ML models (~520MB):
- Embedding model (all-MiniLM-L6-v2): ~80MB
- NLI model (cross-encoder/nli-deberta-v3-base): ~440MB

**Typical times**:
- Fast internet: 2-5 minutes
- Slow internet: 10-15 minutes
- Subsequent starts: <30 seconds (cached)

### Where are models cached?

Models are cached in `./.volumes/models/` (Docker) or `~/.cache/huggingface/` (local).

To check cache:
```bash
# Docker
ls -lh ./.volumes/models/

# Local
ls -lh ~/.cache/huggingface/hub/
```

### How do I update TruthGraph?

```bash
# Pull latest code
git pull origin main

# Rebuild Docker images
docker-compose build

# Restart services
docker-compose up -d

# Run new migrations (if any)
docker exec truthgraph-api alembic upgrade head
```

### Can I run TruthGraph offline?

Yes, after initial setup:
1. Download models on internet-connected system
2. Copy `.volumes/models/` directory to offline system
3. Set `TRANSFORMERS_OFFLINE=1` in `.env`
4. Start normally

---

## Performance & Accuracy

### Why is verification taking >60 seconds?

Common causes:

1. **Large evidence corpus** (>100K documents)
   - **Solution**: Use semantic filtering, reduce `top_k`, or shard data

2. **CPU-only mode** with large batches
   - **Solution**: Use GPU or reduce batch sizes

3. **Network latency** to database
   - **Solution**: Co-locate API and database, use connection pooling

4. **First inference** (model loading)
   - **Solution**: Pre-warm models with health checks

See [Performance Troubleshooting](./troubleshooting/performance.md) for details.

### How do I improve verification speed?

**Quick wins**:
1. **Enable GPU**: 5-10x speedup
   ```bash
   docker-compose -f docker-compose.yml -f docker-compose.gpu.yml up
   ```

2. **Increase batch sizes** (if you have RAM/VRAM):
   ```python
   # In .env or config
   EMBEDDING_BATCH_SIZE=64  # CPU: 32, GPU: 64-128
   NLI_BATCH_SIZE=16       # CPU: 8, GPU: 16-32
   ```

3. **Reduce evidence retrieval** (if acceptable):
   ```json
   {
     "top_k_evidence": 5,  // Instead of 10
     "min_similarity": 0.7  // Instead of 0.5
   }
   ```

4. **Enable caching**:
   - Result caching (default 1 hour TTL)
   - Evidence caching
   - Database query caching

### How do I improve accuracy?

1. **Improve evidence corpus**:
   - Add more high-quality sources
   - Cover more domains
   - Update evidence regularly

2. **Fine-tune models** on your domain:
   - Collect domain-specific training data
   - Fine-tune embedding model for better retrieval
   - Fine-tune NLI model for better verification

3. **Adjust verdict thresholds**:
   ```python
   # In verdict_aggregation_service.py
   HIGH_CONFIDENCE_THRESHOLD = 0.7  # Instead of 0.6
   MIN_EVIDENCE_THRESHOLD = 3       # Instead of 2
   ```

4. **Use hybrid search** (vector + keyword):
   - Better for domain-specific terminology
   - More robust to vocabulary mismatch

### What's the throughput for batch processing?

**CPU (8 cores, 16GB RAM)**:
- Embedding: ~500 texts/second
- NLI: ~2-4 pairs/second
- End-to-end: ~3-5 claims/minute

**GPU (NVIDIA T4, 16GB VRAM)**:
- Embedding: ~2000 texts/second
- NLI: ~10-15 pairs/second
- End-to-end: ~15-20 claims/minute

**Optimization tips**:
- Batch processing (process multiple claims together)
- Parallel workers
- Async I/O for database operations

---

## Models & ML

### Can I use different models?

Yes, TruthGraph supports custom models:

**Embedding models** (sentence-transformers):
```python
# In config or .env
EMBEDDING_MODEL=sentence-transformers/all-mpnet-base-v2  # Higher quality
# or
EMBEDDING_MODEL=sentence-transformers/all-distilroberta-v1  # Faster
```

**NLI models** (HuggingFace):
```python
# In nli_service.py
_model_name = "microsoft/deberta-v3-large"  # Higher accuracy
# or
_model_name = "typeform/distilbert-base-uncased-mnli"  # Faster
```

See [Custom Models Guide](./tutorials/custom_models.md) for details.

### How do I fine-tune models for my domain?

1. **Collect training data**:
   - Domain-specific claim-evidence pairs
   - Labeled with entailment/contradiction/neutral

2. **Fine-tune embedding model**:
   ```python
   from sentence_transformers import SentenceTransformer, InputExample
   model = SentenceTransformer('all-MiniLM-L6-v2')
   # ... fine-tuning code
   ```

3. **Fine-tune NLI model**:
   ```python
   from transformers import AutoModelForSequenceClassification, Trainer
   # ... fine-tuning code
   ```

4. **Update configuration** to use fine-tuned models

### What languages does TruthGraph support?

**Current models** (v0):
- Primary: English
- Limited: Multilingual models can handle other languages but with reduced accuracy

**Future support**:
- Use multilingual models:
  - `paraphrase-multilingual-mpnet-base-v2` (embeddings)
  - `MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7` (NLI)

### How much VRAM do models need?

| Model | VRAM (FP32) | VRAM (FP16) | Notes |
|-------|-------------|-------------|-------|
| all-MiniLM-L6-v2 (embeddings) | 400MB | 200MB | Batch size 32 |
| cross-encoder/nli-deberta-v3-base | 1.2GB | 600MB | Batch size 8 |
| **Total (safe)** | **2GB** | **1GB** | With headroom |

For batch processing, add ~50MB per additional batch item.

---

## Deployment & Scaling

### How do I deploy to production?

See [Deployment Guide](../deployment/README.md).

**Quick checklist**:
- [ ] Use production database (not SQLite)
- [ ] Set strong passwords in `.env`
- [ ] Configure resource limits in `docker-compose.yml`
- [ ] Set up health monitoring
- [ ] Configure logging and log rotation
- [ ] Enable HTTPS (reverse proxy)
- [ ] Set up backups (database + models)
- [ ] Test failover and recovery

### Can I scale TruthGraph horizontally?

**Current (v0)**: Limited horizontal scaling
- Multiple API instances (stateless)
- Single database (PostgreSQL with connection pooling)
- Shared model cache via network volume

**Limitations**:
- ML services are stateful (loaded models)
- Each instance loads full models into memory
- No built-in load balancing for ML workloads

**Recommendations**:
- Vertical scaling (larger instances)
- GPU acceleration for throughput
- Async workers for parallel processing
- Caching to reduce load

**Future (v1+)**:
- Dedicated ML inference service
- Model serving with batching (e.g., TorchServe)
- Distributed task queue
- Multi-region deployment

### How do I monitor TruthGraph in production?

**Built-in monitoring**:
```bash
# Health endpoints
curl http://localhost:8000/health
curl http://localhost:8000/health/detailed

# Metrics endpoint (if enabled)
curl http://localhost:8000/metrics
```

**External monitoring**:
- **Prometheus**: Scrape `/metrics` endpoint
- **Grafana**: Visualize metrics
- **Docker stats**: Monitor resource usage
- **Log aggregation**: ELK stack, Splunk, etc.

**Key metrics to monitor**:
- API response time (target: <5s for verification)
- Memory usage (alert at >80% of limit)
- Error rate (alert at >5%)
- Database connection pool usage
- Model inference latency
- Cache hit rate

### What's the recommended database size?

**Evidence corpus size** affects performance:

| Evidence Count | Database Size | RAM for PG | Recommended Setup |
|----------------|---------------|------------|-------------------|
| 1K-10K | <100MB | 1GB | Development |
| 10K-100K | 100MB-1GB | 2GB | Small production |
| 100K-1M | 1GB-10GB | 4GB | Medium production |
| 1M-10M | 10GB-100GB | 8GB+ | Large production |

**Optimization tips**:
- Regular `VACUUM` and `ANALYZE`
- Proper indexes on embedding columns
- Connection pooling (max 20-50 connections)
- Read replicas for high-read workloads

---

## Development & Integration

### How do I integrate TruthGraph into my application?

**REST API** (recommended):
```python
import httpx

async with httpx.AsyncClient() as client:
    # Verify a claim
    response = await client.post(
        "http://localhost:8000/api/v1/claims/verify",
        json={"claim_text": "The Earth is round"}
    )
    result = response.json()
    print(f"Verdict: {result['verdict']}")
```

**Python SDK** (direct integration):
```python
from truthgraph import TruthGraph

tg = TruthGraph()
result = tg.verify("The Earth is round")
print(f"Verdict: {result['verdict']}")
```

See [Integration Guide](./tutorials/integration.md) for details.

### What API rate limits apply?

Default rate limits (per IP):
- **Standard endpoints**: 100 requests/minute
- **Verification endpoint**: 10 requests/minute (expensive operation)
- **Health checks**: Unlimited

Configure in `.env`:
```bash
RATE_LIMIT_PER_MINUTE=100
VERIFY_RATE_LIMIT_PER_MINUTE=10
```

### How do I handle validation errors?

TruthGraph validates claim text before processing. Handle validation errors:

```python
response = await client.post(
    "http://localhost:8000/api/v1/claims/verify",
    json={"claim_text": "x"}  # Too short
)

if response.status_code == 400:
    error = response.json()
    print(f"Validation failed: {error['error_code']}")
    print(f"Suggestion: {error['suggestion']}")
    # Handle specific error codes
    if error['error_code'] == 'SINGLE_WORD':
        # Prompt user for more context
```

**Common error codes**:
- `EMPTY_TEXT`: Claim is empty or whitespace-only
- `SINGLE_WORD`: Claim has only one word (invalid)
- `MINIMAL_CONTEXT`: Claim is very short (<3 words, warning)
- `ENCODING_MISMATCH`: Invalid UTF-8 encoding
- `EXCESSIVE_LENGTH`: Claim exceeds 500 words (warning)

See [Error Codes Reference](./troubleshooting/integration.md#validation-errors).

### Can I use TruthGraph without Docker?

Yes, but Docker is recommended for easier setup.

**Local installation**:
```bash
# Install Python 3.12+
# Install PostgreSQL 16 with pgvector
# Install Python dependencies
pip install -e ".[ml]"

# Set up database
createdb truthgraph
psql truthgraph < docker/init-db.sql
alembic upgrade head

# Start API
uvicorn truthgraph.main:app --host 0.0.0.0 --port 8000
```

**Considerations**:
- Manage dependencies manually
- Configure PostgreSQL separately
- Handle environment variables
- No automatic health checks or restarts

---

## Troubleshooting

### I'm getting "Model not found" errors

**Cause**: Models not downloaded or cache path incorrect.

**Solution**:
```bash
# Check model cache
ls -lh ./.volumes/models/

# If empty, download manually
docker exec truthgraph-api python -c "
from sentence_transformers import SentenceTransformer
from transformers import AutoModel, AutoTokenizer
SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
AutoModel.from_pretrained('cross-encoder/nli-deberta-v3-base')
"

# Or restart with internet connection
docker-compose down
docker-compose up
```

See [Model Loading Issues](./troubleshooting/models.md#model-not-found) for details.

### API returns 500 errors

**Immediate checks**:
```bash
# Check if API is running
docker ps | grep truthgraph-api

# Check logs for errors
docker logs --tail 100 truthgraph-api

# Check health endpoint
curl http://localhost:8000/health
```

**Common causes**:
1. Database connection failed
2. Models failed to load
3. Out of memory
4. Malformed request

See [API Errors](./troubleshooting/integration.md#api-errors) for debugging steps.

### Database migrations are failing

```bash
# Check current migration version
docker exec truthgraph-api alembic current

# See migration history
docker exec truthgraph-api alembic history

# Try upgrading step-by-step
docker exec truthgraph-api alembic upgrade +1

# If stuck, check logs
docker logs truthgraph-postgres
```

See [Database Issues](./troubleshooting/database.md#migration-failures).

### Docker containers keep restarting

**Check container status**:
```bash
docker-compose ps
```

**Check exit codes**:
```bash
docker ps -a | grep truthgraph
# Exit code 137 = OOM killed
# Exit code 1 = Error during startup
```

**Solutions**:
- **OOM**: Increase Docker memory limit or reduce batch sizes
- **Port conflict**: Change ports in `.env`
- **Missing .env**: Copy `.env.example` to `.env`

See [Container Startup Failures](./troubleshooting/deployment.md#container-startup-failures).

### Where can I find more help?

1. **Search this documentation**:
   - [Troubleshooting Guide](./troubleshooting.md)
   - [Detailed guides](./troubleshooting/)

2. **Check logs** for specific error messages

3. **GitHub Issues**:
   - Search existing issues
   - Create new issue with logs and configuration

4. **Community**:
   - Discussion forums
   - Slack/Discord channels

---

## Related Resources

- [Troubleshooting Guide](./troubleshooting.md) - Diagnostic decision tree
- [Performance Optimization](../performance/optimization-guide.md) - Speed and accuracy tuning
- [Deployment Guide](../deployment/README.md) - Production deployment
- [API Reference](../api/README.md) - Complete API documentation
- [Architecture Overview](../architecture/README.md) - System design and components
