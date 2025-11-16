# Model Loading Issues

This guide helps troubleshoot ML model loading problems in TruthGraph.

## Quick Diagnosis

| Symptom | Likely Issue | Section |
|---------|--------------|---------|
| `RuntimeError: Failed to load embedding model` | Model files not cached | [Model Not Found](#model-not-found) |
| `RuntimeError: Failed to load NLI model` | Download interrupted or corrupt | [Download Failures](#download-failures) |
| `No space left on device` | Insufficient disk space | [Disk Space Issues](#disk-space-issues) |
| Models load but inference fails | Wrong model version or corrupted files | [Corrupted Models](#corrupted-models) |
| Slow model loading (>5 minutes) | Network issues or large model download | [Slow Downloads](#slow-downloads) |
| `ModuleNotFoundError: No module named 'sentence_transformers'` | Missing ML dependencies | [Missing Dependencies](#missing-dependencies) |

---

## Model Not Found

### Problem

API fails to start with error:

```
RuntimeError: Failed to load embedding model: Model 'sentence-transformers/all-MiniLM-L6-v2' not found
```

or

```
RuntimeError: Failed to load NLI model: OSError: cross-encoder/nli-deberta-v3-base is not a local folder and is not a valid model identifier
```

### Causes

1. **Models not downloaded** during first startup
2. **Wrong cache directory** path or permissions
3. **Offline mode** enabled without cached models
4. **Network connectivity** issues during download

### Solutions

#### 1. Check Model Cache

**Docker**:
```bash
# Check if models are cached
ls -lh ./.volumes/models/

# Should see directories like:
# models--sentence-transformers--all-MiniLM-L6-v2/
# models--cross-encoder--nli-deberta-v3-base/
```

**Local installation**:
```bash
# Check HuggingFace cache
ls -lh ~/.cache/huggingface/hub/

# or on Windows
dir %USERPROFILE%\.cache\huggingface\hub
```

#### 2. Manual Model Download

**Docker** (recommended):
```bash
# Ensure you have internet connection
docker-compose down

# Remove old containers
docker-compose rm -f api

# Restart and watch logs
docker-compose up api

# Monitor download progress
docker logs -f truthgraph-api
```

**Python script** (if Docker fails):
```bash
docker exec -it truthgraph-api python -c "
import logging
logging.basicConfig(level=logging.INFO)

from sentence_transformers import SentenceTransformer
from transformers import AutoTokenizer, AutoModelForSequenceClassification

print('Downloading embedding model...')
emb = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
print(f'Embedding model loaded: {emb.get_sentence_embedding_dimension()} dims')

print('Downloading NLI model...')
tokenizer = AutoTokenizer.from_pretrained('cross-encoder/nli-deberta-v3-base')
nli = AutoModelForSequenceClassification.from_pretrained('cross-encoder/nli-deberta-v3-base')
print(f'NLI model loaded: {nli.config.num_labels} labels')

print('All models downloaded successfully!')
"
```

**Local installation**:
```bash
python -m truthgraph.services.ml.embedding_service
python -m truthgraph.services.ml.nli_service
```

#### 3. Verify Cache Permissions

```bash
# Docker
# Ensure volume has correct permissions
sudo chown -R 1000:1000 ./.volumes/models/
chmod -R 755 ./.volumes/models/

# Local
# Ensure cache directory is writable
chmod -R 755 ~/.cache/huggingface/
```

#### 4. Check Environment Variables

```bash
# In .env or environment
cat .env | grep -i cache

# Should have:
HF_HOME=/root/.cache/huggingface
HUGGINGFACE_HUB_CACHE=/root/.cache/huggingface

# Verify in container
docker exec truthgraph-api env | grep HF_HOME
```

### Expected Behavior

**Successful model loading logs**:
```json
{"event": "loading_embedding_model", "model": "sentence-transformers/all-MiniLM-L6-v2", "device": "cpu"}
{"event": "model_loaded", "embedding_dimension": 384, "duration_ms": 1234}
{"event": "loading_nli_model", "model": "cross-encoder/nli-deberta-v3-base", "device": "cpu"}
{"event": "nli_model_loaded", "device": "cpu", "memory_allocated_mb": 0}
```

---

## Download Failures

### Problem

Model downloads start but fail partway through:

```
HTTPError: 503 Server Error: Service Unavailable for url: https://huggingface.co/...
```

or

```
OSError: [Errno 28] No space left on device
```

### Causes

1. **HuggingFace Hub** temporarily unavailable
2. **Slow network** causing timeouts
3. **Insufficient disk space** during download
4. **Firewall/proxy** blocking downloads

### Solutions

#### 1. Retry with Exponential Backoff

Models auto-retry on transient failures. Wait 2-5 minutes and check logs:

```bash
docker logs -f truthgraph-api 2>&1 | grep -i "download\|model"
```

#### 2. Increase Download Timeout

Add to `.env`:
```bash
# Increase timeout for slow connections (seconds)
HF_HUB_DOWNLOAD_TIMEOUT=600
```

#### 3. Manual Download via Python

```python
# Run in container or local Python
from huggingface_hub import snapshot_download

# Download embedding model
snapshot_download(
    repo_id="sentence-transformers/all-MiniLM-L6-v2",
    cache_dir="/root/.cache/huggingface",  # or ~/.cache/huggingface
    resume_download=True,  # Resume interrupted downloads
)

# Download NLI model
snapshot_download(
    repo_id="cross-encoder/nli-deberta-v3-base",
    cache_dir="/root/.cache/huggingface",
    resume_download=True,
)
```

#### 4. Use Mirror or Proxy

If HuggingFace Hub is blocked:

```bash
# Use mirror (example: Chinese mirror)
export HF_ENDPOINT=https://hf-mirror.com

# Or use proxy
export HTTP_PROXY=http://your-proxy:port
export HTTPS_PROXY=http://your-proxy:port
```

#### 5. Pre-download and Copy

On machine with internet:
```bash
python -c "
from sentence_transformers import SentenceTransformer
SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
"

# Copy cache to target machine
tar czf models-cache.tar.gz ~/.cache/huggingface/
# Transfer models-cache.tar.gz to target machine
# Extract in same location
```

---

## Disk Space Issues

### Problem

```
OSError: [Errno 28] No space left on device
```

### Causes

Model downloads require ~1GB of free disk space:
- Embedding model: ~80MB
- NLI model: ~440MB
- Temporary download files: ~500MB during download

### Solutions

#### 1. Check Available Disk Space

```bash
# Host system
df -h

# Inside container
docker exec truthgraph-api df -h

# Check model volume specifically
du -sh ./.volumes/models/
```

#### 2. Clean Up Old Files

```bash
# Remove old Docker images
docker image prune -a

# Remove stopped containers
docker container prune

# Remove unused volumes
docker volume prune

# Clean HuggingFace cache (keeps only latest)
docker exec truthgraph-api python -c "
from huggingface_hub import scan_cache_dir
cache_info = scan_cache_dir()
print(f'Cache uses {cache_info.size_on_disk / 1e9:.2f} GB')

# Delete old revisions
delete_strategy = cache_info.delete_revisions(*[
    repo.refs[-1] for repo in cache_info.repos if len(repo.refs) > 1
])
print(f'Will free {delete_strategy.expected_freed_size / 1e9:.2f} GB')
delete_strategy.execute()
"
```

#### 3. Allocate More Space

**Docker Desktop**:
- Settings > Resources > Disk image size
- Increase to at least 20GB

**Linux**:
- Ensure `/var/lib/docker` partition has >10GB free
- Or mount `.volumes/` on partition with more space

#### 4. Use External Volume

```yaml
# In docker-compose.yml
volumes:
  - /mnt/large-disk/models:/root/.cache/huggingface
```

### Disk Space Requirements

| Component | Size | Notes |
|-----------|------|-------|
| Embedding model | 80MB | Cached permanently |
| NLI model | 440MB | Cached permanently |
| Temporary downloads | 500MB | Deleted after extraction |
| Docker images | 2-3GB | One-time |
| PostgreSQL data | Variable | Depends on evidence corpus |
| **Minimum total** | **5GB** | For basic operation |
| **Recommended** | **20GB** | With headroom for data |

---

## Corrupted Models

### Problem

Models load but inference fails with cryptic errors:

```
RuntimeError: CUDA error: invalid device ordinal
```

or

```
AttributeError: 'NoneType' object has no attribute 'encode'
```

### Causes

1. **Interrupted download** left partial files
2. **Disk corruption** damaged cached files
3. **Version mismatch** between model and library

### Solutions

#### 1. Clear Model Cache and Re-download

```bash
# Docker - nuclear option
docker-compose down
rm -rf ./.volumes/models/*
docker-compose up

# Local installation
rm -rf ~/.cache/huggingface/hub/models--sentence-transformers*
rm -rf ~/.cache/huggingface/hub/models--cross-encoder*
# Restart API to trigger re-download
```

#### 2. Verify Model Integrity

```bash
docker exec truthgraph-api python -c "
from sentence_transformers import SentenceTransformer
import torch

# Test embedding model
print('Testing embedding model...')
model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
embedding = model.encode('Test sentence')
assert len(embedding) == 384, f'Wrong dimension: {len(embedding)}'
print(f'Embedding model OK: {embedding[:3]}...')

# Test NLI model
print('Testing NLI model...')
from transformers import AutoTokenizer, AutoModelForSequenceClassification
tokenizer = AutoTokenizer.from_pretrained('cross-encoder/nli-deberta-v3-base')
nli_model = AutoModelForSequenceClassification.from_pretrained('cross-encoder/nli-deberta-v3-base')
inputs = tokenizer('premise', 'hypothesis', return_tensors='pt')
outputs = nli_model(**inputs)
assert outputs.logits.shape[1] == 3, f'Wrong output shape: {outputs.logits.shape}'
print(f'NLI model OK: {outputs.logits.shape}')

print('All models verified successfully!')
"
```

#### 3. Check Library Versions

```bash
docker exec truthgraph-api pip list | grep -E "transformers|sentence-transformers|torch"

# Should see compatible versions:
# torch>=2.1.0
# transformers>=4.35.0
# sentence-transformers>=2.2.2
```

If versions mismatch:
```bash
docker-compose build --no-cache api
docker-compose up -d
```

---

## Slow Downloads

### Problem

Model downloads take >15 minutes.

### Expected Download Times

| Connection | Embedding Model | NLI Model | Total |
|------------|-----------------|-----------|-------|
| Fast (50 Mbps) | 30s | 2min | 2.5min |
| Medium (10 Mbps) | 2min | 10min | 12min |
| Slow (2 Mbps) | 10min | 50min | 60min |

### Solutions

#### 1. Use Faster Network

- Connect via Ethernet instead of WiFi
- Download during off-peak hours
- Use workplace/university network if available

#### 2. Enable Resume on Interruption

HuggingFace Hub automatically resumes interrupted downloads. If download stops:
- Just restart container - it will resume
- Don't delete cache - partial files will be reused

#### 3. Download Models Separately

Download on faster machine, transfer via USB/network:

```bash
# On fast machine
python -c "
from sentence_transformers import SentenceTransformer
from transformers import AutoModel
SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
AutoModel.from_pretrained('cross-encoder/nli-deberta-v3-base')
"

# Create tarball
cd ~/.cache/huggingface
tar czf models.tar.gz hub/

# Transfer to target machine
scp models.tar.gz user@target:/tmp/

# On target machine
cd ~/.cache/huggingface
tar xzf /tmp/models.tar.gz
```

#### 4. Monitor Progress

```bash
# Watch download in real-time
watch -n 1 'du -sh ./.volumes/models/'

# Or monitor logs
docker logs -f truthgraph-api 2>&1 | grep -i "download\|fetch"
```

---

## Missing Dependencies

### Problem

```
ModuleNotFoundError: No module named 'sentence_transformers'
```

or

```
ImportError: cannot import name 'SentenceTransformer' from 'sentence_transformers'
```

### Causes

1. **ML dependencies not installed** (missing `[ml]` extra)
2. **Virtual environment** not activated
3. **Wrong Python version** (need 3.12+)

### Solutions

#### 1. Install ML Dependencies

**Docker** (rebuild):
```bash
docker-compose build --no-cache api
docker-compose up -d
```

**Local installation**:
```bash
# Install with ML extras
pip install -e ".[ml]"

# Verify installation
pip list | grep -E "torch|transformers|sentence"
```

#### 2. Check Python Version

```bash
# Docker
docker exec truthgraph-api python --version
# Should be Python 3.12+

# Local
python --version
```

#### 3. Verify Installation

```bash
# Test imports
docker exec truthgraph-api python -c "
import sentence_transformers
import transformers
import torch
print(f'sentence-transformers: {sentence_transformers.__version__}')
print(f'transformers: {transformers.__version__}')
print(f'torch: {torch.__version__}')
"
```

---

## Debugging Tips

### Enable Verbose Logging

```bash
# In .env
LOG_LEVEL=DEBUG
TRANSFORMERS_VERBOSITY=debug

# Restart
docker-compose restart api
```

### Check Model Loading Sequence

Expected startup sequence:
1. API starts, imports modules
2. EmbeddingService singleton created (lazy)
3. First request triggers `_load_model()`
4. Embedding model downloads/loads
5. NLIService singleton created (lazy)
6. First NLI request triggers `_load_model()`
7. NLI model downloads/loads

### Monitor Memory During Load

```bash
# Watch memory usage during model loading
watch -n 1 'docker stats --no-stream truthgraph-api'

# Embedding model: ~400MB increase
# NLI model: ~700MB increase
# Total: ~1.5GB with overhead
```

### Test Models Independently

Create test script:

```python
# test_models.py
import logging
logging.basicConfig(level=logging.INFO)

def test_embedding_service():
    from truthgraph.services.ml.embedding_service import EmbeddingService
    service = EmbeddingService.get_instance()
    embedding = service.embed_text("Test")
    assert len(embedding) == 384
    print("Embedding service: OK")

def test_nli_service():
    from truthgraph.services.ml.nli_service import get_nli_service
    service = get_nli_service()
    result = service.verify_single("The sky is blue", "Sky has color")
    assert result.label in ["entailment", "neutral", "contradiction"]
    print(f"NLI service: OK (label={result.label})")

if __name__ == "__main__":
    test_embedding_service()
    test_nli_service()
    print("All services OK!")
```

Run:
```bash
docker exec truthgraph-api python test_models.py
```

---

## Prevention

### Pre-warm Models

Add health check that loads models:

```bash
# After startup, trigger model loading
curl http://localhost:8000/health/detailed

# Or explicitly load via API
curl -X POST http://localhost:8000/api/v1/ml/embeddings \
  -H "Content-Type: application/json" \
  -d '{"texts": ["warmup"]}'
```

### Monitor Model Cache

Add monitoring:
```bash
# Add to cron or monitoring script
du -sh ./.volumes/models/ > /var/log/truthgraph-model-cache.log
```

### Document Custom Models

If using custom models, document in `.env.example`:
```bash
# Custom embedding model (optional)
# EMBEDDING_MODEL=sentence-transformers/all-mpnet-base-v2

# Custom NLI model (optional)
# NLI_MODEL=microsoft/deberta-v3-large
```

### Test After Updates

After pulling updates:
```bash
# Verify models still work
docker exec truthgraph-api python -c "
from truthgraph.services.ml.embedding_service import EmbeddingService
from truthgraph.services.ml.nli_service import get_nli_service
EmbeddingService.get_instance().embed_text('test')
get_nli_service().verify_single('A', 'B')
print('Models OK')
"
```

---

## Related Resources

- [Main Troubleshooting Guide](../troubleshooting.md)
- [Performance Issues](./performance.md) - If models load but are slow
- [Memory Issues](./memory.md) - If running out of memory during load
- [Deployment Guide](../../deployment/README.md) - Production setup
