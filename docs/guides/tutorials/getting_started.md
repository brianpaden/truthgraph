# Getting Started with TruthGraph

**Learning Objectives:**
- Set up TruthGraph locally using Docker
- Verify your first claim
- Understand the response format
- Check system health status

## Prerequisites

Before you begin, ensure you have:

- **Docker Desktop** installed ([Download here](https://www.docker.com/products/docker-desktop))
- **Task runner** installed ([Install guide](https://taskfile.dev/installation/))
- **8GB RAM minimum** (16GB recommended for ML models)
- **5GB free disk space** for Docker images and models
- **Basic command line knowledge**

**Optional:**
- **Python 3.11+** for running local examples
- **curl** or **httpx** for API testing
- **Git** for cloning the repository

## Step 1: Initial Setup

### Clone the Repository

```bash
# Clone the TruthGraph repository
git clone https://github.com/yourusername/truthgraph.git
cd truthgraph
```

### Configure Environment

```bash
# Create environment file from template
task setup
```

This command will:
- Copy `.env.example` to `.env`
- Build Docker containers
- Download required dependencies

**Expected Output:**
```
✓ .env created
✓ Docker images built
✓ Setup complete! Run task dev to start services
```

### Review Configuration

Open `.env` and verify the default settings:

```bash
# Database
POSTGRES_DB=truthgraph
POSTGRES_USER=truthgraph
POSTGRES_PASSWORD=changeme_to_secure_password
POSTGRES_PORT=5432

# API
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO
```

**Note:** For production deployment, change `POSTGRES_PASSWORD` to a secure value.

## Step 2: Start Services

Start the development environment:

```bash
task dev
```

**Expected Output:**
```
✓ Services starting...
  PostgreSQL at localhost:5432
  API at http://localhost:8000
  Frontend (htmx) at http://localhost:5000
  API Docs at http://localhost:8000/docs
Run task logs to view logs
```

**Verify Services:**

```bash
# Check Docker containers are running
docker ps

# Should show:
# - truthgraph-postgres
# - truthgraph-api
# - truthgraph-frontend
```

## Step 3: Initialize Database

Run database migrations to set up the schema:

```bash
task db:migrate
```

**Expected Output:**
```
INFO [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO [alembic.runtime.migration] Will assume transactional DDL.
INFO [alembic.runtime.migration] Running upgrade -> 20251020_0000_phase1_base_tables
INFO [alembic.runtime.migration] Running upgrade 20251020_0000_phase1_base_tables -> 20251025_0000_phase2_ml_tables
✓ Database migrations applied
```

## Step 4: Load Sample Evidence

Load sample evidence data for claim verification:

```bash
task data:seed
```

**Expected Output:**
```
Loading evidence corpus...
✓ Processed 250 items
✓ Generated embeddings (batch_size=32)
✓ Evidence data loaded successfully
```

**What This Does:**
- Loads 250 general knowledge facts from `data/samples/evidence_corpus.csv`
- Generates embeddings using the sentence-transformers model
- Stores vectors in PostgreSQL with pgvector extension

## Step 5: Check System Health

Verify all services are healthy:

```bash
curl http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-11-15T12:00:00Z",
  "services": {
    "database": {
      "status": "healthy",
      "latency_ms": 5.2
    },
    "embedding_service": {
      "status": "healthy",
      "latency_ms": 12.3
    },
    "nli_service": {
      "status": "healthy",
      "latency_ms": 45.7
    }
  },
  "version": "2.0.0"
}
```

**Health Status Meanings:**
- **healthy**: Service is operational
- **degraded**: Service is slow but functional
- **unhealthy**: Service is not responding

## Step 6: Your First Verification

Now let's verify a claim using the API!

### Using curl

```bash
curl -X POST "http://localhost:8000/api/v1/verify" \
  -H "Content-Type: application/json" \
  -d '{
    "claim": "The Earth orbits around the Sun",
    "max_evidence": 5,
    "confidence_threshold": 0.7
  }'
```

### Using Python

Create a file `test_verify.py`:

```python
import httpx

response = httpx.post(
    "http://localhost:8000/api/v1/verify",
    json={
        "claim": "The Earth orbits around the Sun",
        "max_evidence": 5,
        "confidence_threshold": 0.7
    },
    timeout=30.0
)

result = response.json()
print(f"Verdict: {result['verdict']}")
print(f"Confidence: {result['confidence']:.2%}")
print(f"Evidence count: {len(result['evidence'])}")
```

Run it:
```bash
python test_verify.py
```

### Using JavaScript/Node.js

Create a file `test_verify.js`:

```javascript
const response = await fetch('http://localhost:8000/api/v1/verify', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    claim: 'The Earth orbits around the Sun',
    max_evidence: 5,
    confidence_threshold: 0.7
  })
});

const result = await response.json();
console.log(`Verdict: ${result.verdict}`);
console.log(`Confidence: ${(result.confidence * 100).toFixed(1)}%`);
console.log(`Evidence count: ${result.evidence.length}`);
```

Run it:
```bash
node test_verify.js
```

## Understanding the Response

**Successful Response:**

```json
{
  "verdict": "SUPPORTED",
  "confidence": 0.87,
  "evidence": [
    {
      "evidence_id": "123e4567-e89b-12d3-a456-426614174000",
      "content": "The Earth revolves around the Sun in an elliptical orbit...",
      "source_url": "https://example.com/astronomy",
      "nli_label": "entailment",
      "nli_confidence": 0.91,
      "similarity": 0.85
    }
  ],
  "explanation": "The claim is strongly supported by astronomical evidence with high confidence.",
  "claim_id": "223e4567-e89b-12d3-a456-426614174000",
  "processing_time_ms": 1250.5
}
```

**Response Fields:**

| Field | Description | Values |
|-------|-------------|--------|
| `verdict` | Final verification verdict | `SUPPORTED`, `REFUTED`, `INSUFFICIENT` |
| `confidence` | Confidence score (0-1) | Higher is more confident |
| `evidence` | Array of evidence items | Up to `max_evidence` items |
| `explanation` | Human-readable explanation | Text description |
| `processing_time_ms` | Total processing time | Milliseconds |

**Evidence Item Fields:**

| Field | Description |
|-------|-------------|
| `evidence_id` | Unique identifier for evidence |
| `content` | Evidence text content |
| `source_url` | Original source URL (if available) |
| `nli_label` | Relationship to claim: `entailment`, `contradiction`, `neutral` |
| `nli_confidence` | Confidence in NLI prediction (0-1) |
| `similarity` | Semantic similarity to claim (0-1) |

**Verdict Meanings:**

- **SUPPORTED**: Evidence entails the claim (claim is likely true)
- **REFUTED**: Evidence contradicts the claim (claim is likely false)
- **INSUFFICIENT**: Not enough evidence or conflicting evidence

## Common Issues

### Issue: Port Already in Use

**Error:**
```
Error starting userland proxy: listen tcp4 0.0.0.0:8000: bind: address already in use
```

**Solution:**
```bash
# Change API_PORT in .env
API_PORT=8001

# Restart services
task restart
```

### Issue: Models Not Downloading

**Error:**
```
RuntimeError: Model 'all-MiniLM-L6-v2' not found
```

**Solution:**
```bash
# Warmup ML models manually
task ml:warmup

# Check Docker logs
task logs:api
```

### Issue: Database Connection Refused

**Error:**
```
sqlalchemy.exc.OperationalError: could not connect to server
```

**Solution:**
```bash
# Check PostgreSQL is running
docker ps | grep postgres

# View database logs
task logs:db

# Restart services
task restart
```

### Issue: Out of Memory

**Error:**
```
Killed (Out of memory)
```

**Solution:**
1. Increase Docker memory limit to 8GB minimum
2. Reduce batch sizes in verification requests
3. Close other applications

**Docker Desktop Settings:**
- Open Docker Desktop
- Settings → Resources → Memory
- Increase to 8GB or higher
- Apply & Restart

## Next Steps

Congratulations! You've successfully set up TruthGraph and verified your first claim.

### Continue Learning:

1. **Basic Usage**: Learn common verification patterns
   - See [Basic Usage Tutorial](basic_usage.md)

2. **API Integration**: Integrate TruthGraph into your application
   - See [Integration Guide](integration.md)

3. **Advanced Features**: Custom models, batch processing, performance tuning
   - See [Advanced Usage](advanced_usage.md)

4. **Production Deployment**: Deploy to production environment
   - See [Deployment Guide](deployment.md)

### Explore the API:

- **Interactive Docs**: http://localhost:8000/docs (Swagger UI)
- **API Reference**: http://localhost:8000/redoc (ReDoc)
- **OpenAPI Spec**: http://localhost:8000/openapi.json

### Useful Commands:

```bash
# View all logs
task logs

# View API logs only
task logs:api

# Check database status
task db:migrate:status

# Run tests
task test

# Stop services
task down

# Reset everything
task reset
```

## Getting Help

If you encounter issues:

1. **Check Logs**: `task logs:api` for error details
2. **Health Status**: `curl http://localhost:8000/health`
3. **Troubleshooting Guide**: [docs/guides/troubleshooting.md](../troubleshooting.md)
4. **FAQ**: [docs/guides/faq.md](../faq.md)
5. **GitHub Issues**: Report bugs or request features

## Summary

You've learned to:
- Set up TruthGraph with Docker
- Initialize the database and load evidence
- Verify claims via the REST API
- Understand verification responses
- Troubleshoot common issues

Ready to dive deeper? Continue to [Basic Usage](basic_usage.md) to explore more verification patterns.
