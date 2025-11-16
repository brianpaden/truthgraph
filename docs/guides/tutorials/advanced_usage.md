# Advanced Usage Guide

**Learning Objectives:**
- Implement batch processing strategies
- Customize ML models and configuration
- Manage evidence corpus
- Implement caching strategies
- Monitor performance metrics

## Prerequisites

- Understanding of [Basic Usage](basic_usage.md)
- Familiarity with [Integration](integration.md) patterns
- Python 3.11+ or Node.js 18+ installed

## Batch Processing

### Sequential Batch Processing

Process multiple claims with rate limit awareness:

```python
"""Sequential batch processing with rate limiting."""

import time
from typing import List, Dict, Any
from truthgraph_client import TruthGraphClient


def verify_claims_sequential(
    claims: List[str],
    client: TruthGraphClient,
    delay: float = 12.0  # 5/min = 12s between requests
) -> List[Dict[str, Any]]:
    """
    Verify claims sequentially with rate limit delays.

    Args:
        claims: List of claims to verify
        client: TruthGraph client instance
        delay: Delay between requests in seconds

    Returns:
        List of verification results
    """
    results = []

    for i, claim in enumerate(claims):
        print(f"Verifying {i+1}/{len(claims)}: {claim[:50]}...")

        result = client.verify(claim)
        results.append(result)

        # Rate limit safety delay (except for last request)
        if i < len(claims) - 1:
            time.sleep(delay)

    return results


# Example usage
claims = [
    "The Earth orbits the Sun",
    "Water boils at 100°C at sea level",
    "Python was created by Guido van Rossum"
]

with TruthGraphClient() as client:
    results = verify_claims_sequential(claims, client)

    for claim, result in zip(claims, results):
        print(f"\n{claim}")
        print(f"  Verdict: {result['verdict']}")
        print(f"  Confidence: {result['confidence']:.2%}")
```

### Concurrent Batch Processing

Use async for concurrent processing:

```python
"""Concurrent batch processing with concurrency control."""

import asyncio
from typing import List, Dict, Any, Optional


async def verify_claims_concurrent(
    claims: List[str],
    max_concurrent: int = 3,  # Stay under 5/min limit
    batch_delay: float = 60.0  # Delay between batches
) -> List[Optional[Dict[str, Any]]]:
    """
    Verify claims concurrently with controlled concurrency.

    Args:
        claims: List of claims to verify
        max_concurrent: Maximum concurrent requests
        batch_delay: Delay between batches in seconds

    Returns:
        List of verification results
    """
    from async_truthgraph_client import AsyncTruthGraphClient

    async with AsyncTruthGraphClient() as client:
        # Process in batches to respect rate limits
        results = []
        batch_size = max_concurrent

        for i in range(0, len(claims), batch_size):
            batch = claims[i:i + batch_size]
            print(f"Processing batch {i//batch_size + 1}...")

            # Create tasks for this batch
            tasks = [client.verify(claim) for claim in batch]

            # Execute batch concurrently
            batch_results = await asyncio.gather(*tasks, return_exceptions=True)
            results.extend(batch_results)

            # Delay before next batch (except last)
            if i + batch_size < len(claims):
                print(f"Waiting {batch_delay}s before next batch...")
                await asyncio.sleep(batch_delay)

        return results


# Example usage
async def main():
    claims = [f"Claim {i}" for i in range(15)]
    results = await verify_claims_concurrent(claims, max_concurrent=3)

    for claim, result in zip(claims, results):
        if isinstance(result, Exception):
            print(f"{claim}: Error - {result}")
        else:
            print(f"{claim}: {result['verdict']}")


asyncio.run(main())
```

### Smart Batching with Queue

Implement a queue-based batch processor:

```python
"""Queue-based batch processor with smart scheduling."""

import asyncio
from asyncio import Queue
from typing import List, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class VerificationJob:
    """Verification job for queue."""
    claim: str
    priority: int = 0
    submitted_at: datetime = None

    def __post_init__(self):
        if self.submitted_at is None:
            self.submitted_at = datetime.now()


class BatchProcessor:
    """Smart batch processor for claim verification."""

    def __init__(
        self,
        rate_limit: int = 5,
        rate_window: int = 60,
        max_queue_size: int = 1000
    ):
        """
        Initialize batch processor.

        Args:
            rate_limit: Maximum requests per window
            rate_window: Time window in seconds
            max_queue_size: Maximum queue size
        """
        self.rate_limit = rate_limit
        self.rate_window = rate_window
        self.queue = Queue(maxsize=max_queue_size)
        self.results = {}
        self.running = False

    async def submit(self, claim: str, priority: int = 0) -> str:
        """
        Submit claim for verification.

        Args:
            claim: Claim text
            priority: Priority (higher = first)

        Returns:
            Job ID for tracking
        """
        job = VerificationJob(claim=claim, priority=priority)
        job_id = f"{hash(claim)}_{job.submitted_at.timestamp()}"

        await self.queue.put((priority, job_id, job))
        return job_id

    async def get_result(self, job_id: str) -> Optional[dict]:
        """Get verification result by job ID."""
        return self.results.get(job_id)

    async def start(self):
        """Start processing queue."""
        from async_truthgraph_client import AsyncTruthGraphClient

        self.running = True
        request_times = []

        async with AsyncTruthGraphClient() as client:
            while self.running:
                try:
                    # Get next job (priority queue)
                    priority, job_id, job = await asyncio.wait_for(
                        self.queue.get(),
                        timeout=1.0
                    )

                    # Rate limiting: remove old timestamps
                    now = datetime.now()
                    request_times = [
                        t for t in request_times
                        if now - t < timedelta(seconds=self.rate_window)
                    ]

                    # Wait if at rate limit
                    if len(request_times) >= self.rate_limit:
                        oldest = min(request_times)
                        wait_time = (oldest + timedelta(seconds=self.rate_window) - now).total_seconds()
                        if wait_time > 0:
                            print(f"Rate limit reached, waiting {wait_time:.1f}s...")
                            await asyncio.sleep(wait_time)
                            continue

                    # Process verification
                    print(f"Processing: {job.claim[:50]}...")
                    result = await client.verify(job.claim)
                    self.results[job_id] = result
                    request_times.append(datetime.now())

                    self.queue.task_done()

                except asyncio.TimeoutError:
                    continue  # No jobs in queue

    async def stop(self):
        """Stop processing queue."""
        self.running = False


# Example usage
async def main():
    processor = BatchProcessor(rate_limit=5, rate_window=60)

    # Start processor in background
    processor_task = asyncio.create_task(processor.start())

    # Submit jobs
    job_ids = []
    claims = [f"Claim {i}" for i in range(20)]

    for i, claim in enumerate(claims):
        # Higher priority for earlier claims
        job_id = await processor.submit(claim, priority=-i)
        job_ids.append(job_id)
        print(f"Submitted job {job_id}")

    # Wait for all jobs to complete
    await processor.queue.join()

    # Get results
    for job_id in job_ids:
        result = await processor.get_result(job_id)
        if result:
            print(f"Job {job_id}: {result['verdict']}")

    # Stop processor
    await processor.stop()
    await processor_task


asyncio.run(main())
```

## Custom Configuration

### Environment-Based Configuration

Configure via environment variables:

```python
"""Environment-based configuration."""

import os
from dataclasses import dataclass


@dataclass
class TruthGraphConfig:
    """TruthGraph configuration."""

    base_url: str = os.getenv('TRUTHGRAPH_BASE_URL', 'http://localhost:8000')
    timeout: float = float(os.getenv('TRUTHGRAPH_TIMEOUT', '30.0'))
    max_retries: int = int(os.getenv('TRUTHGRAPH_MAX_RETRIES', '3'))

    # Verification defaults
    max_evidence: int = int(os.getenv('TRUTHGRAPH_MAX_EVIDENCE', '10'))
    confidence_threshold: float = float(os.getenv('TRUTHGRAPH_CONFIDENCE_THRESHOLD', '0.7'))
    search_mode: str = os.getenv('TRUTHGRAPH_SEARCH_MODE', 'hybrid')

    # Caching
    cache_enabled: bool = os.getenv('TRUTHGRAPH_CACHE_ENABLED', 'false').lower() == 'true'
    cache_ttl: int = int(os.getenv('TRUTHGRAPH_CACHE_TTL', '3600'))

    @classmethod
    def from_env(cls) -> 'TruthGraphConfig':
        """Create configuration from environment variables."""
        return cls()


# Example .env file:
"""
TRUTHGRAPH_BASE_URL=http://localhost:8000
TRUTHGRAPH_TIMEOUT=30.0
TRUTHGRAPH_MAX_RETRIES=3
TRUTHGRAPH_MAX_EVIDENCE=15
TRUTHGRAPH_CONFIDENCE_THRESHOLD=0.75
TRUTHGRAPH_SEARCH_MODE=hybrid
TRUTHGRAPH_CACHE_ENABLED=true
TRUTHGRAPH_CACHE_TTL=3600
"""

# Usage
config = TruthGraphConfig.from_env()
client = TruthGraphClient(
    base_url=config.base_url,
    timeout=config.timeout,
    max_retries=config.max_retries
)
```

### Configuration File

Use YAML/JSON configuration:

```python
"""YAML/JSON configuration support."""

import yaml
import json
from pathlib import Path
from typing import Optional


class ConfigLoader:
    """Configuration loader for multiple formats."""

    @staticmethod
    def load_yaml(path: str) -> dict:
        """Load YAML configuration."""
        with open(path, 'r') as f:
            return yaml.safe_load(f)

    @staticmethod
    def load_json(path: str) -> dict:
        """Load JSON configuration."""
        with open(path, 'r') as f:
            return json.load(f)

    @classmethod
    def load(cls, path: str) -> dict:
        """Load configuration from file (auto-detect format)."""
        path = Path(path)

        if path.suffix in ['.yaml', '.yml']:
            return cls.load_yaml(str(path))
        elif path.suffix == '.json':
            return cls.load_json(str(path))
        else:
            raise ValueError(f"Unsupported config format: {path.suffix}")


# Example config.yaml:
"""
truthgraph:
  base_url: http://localhost:8000
  timeout: 30.0
  max_retries: 3

  defaults:
    max_evidence: 15
    confidence_threshold: 0.75
    search_mode: hybrid

  caching:
    enabled: true
    backend: redis
    ttl: 3600
    redis_url: redis://localhost:6379
"""

# Usage
config = ConfigLoader.load('config.yaml')
client = TruthGraphClient(
    base_url=config['truthgraph']['base_url'],
    timeout=config['truthgraph']['timeout']
)
```

## Evidence Corpus Management

### Adding Evidence

Add custom evidence to the corpus:

```bash
# Prepare CSV file with evidence
cat > my_evidence.csv << EOF
content,source_url,tenant_id
"The Eiffel Tower is 330 meters tall","https://example.com/eiffel","default"
"Paris is the capital of France","https://example.com/paris","default"
EOF

# Load into TruthGraph
docker-compose exec api python scripts/embed_corpus.py \
  my_evidence.csv \
  --format csv \
  --batch-size 32
```

### Programmatic Evidence Addition

```python
"""Add evidence programmatically."""

import httpx


def add_evidence_batch(
    evidence_items: list[dict],
    base_url: str = "http://localhost:8000"
) -> dict:
    """
    Add evidence items to corpus.

    Args:
        evidence_items: List of dicts with 'content', 'source_url'
        base_url: TruthGraph API base URL

    Returns:
        Response with added evidence IDs
    """
    # Note: This would require a custom endpoint
    # For now, use the corpus loading script

    # Example structure:
    for item in evidence_items:
        print(f"Adding: {item['content'][:50]}...")

    # Would call: POST /api/v1/evidence/batch
    # return response.json()


# Example usage
evidence = [
    {
        "content": "The speed of light is 299,792,458 meters per second",
        "source_url": "https://example.com/physics"
    },
    {
        "content": "Water is composed of hydrogen and oxygen (H2O)",
        "source_url": "https://example.com/chemistry"
    }
]

# add_evidence_batch(evidence)
```

### Evidence Filtering

Filter evidence by tenant or source:

```python
"""Filter evidence during search."""

response = httpx.post(
    "http://localhost:8000/api/v1/search",
    json={
        "query": "climate change",
        "limit": 10,
        "tenant_id": "science",  # Filter by tenant
        "source_filter": "https://trusted-source.com"  # Filter by source
    }
)
```

## Advanced Caching

### Redis-Based Caching

```python
"""Redis caching for verification results."""

import json
import hashlib
from typing import Optional
import redis


class RedisCachedClient(TruthGraphClient):
    """TruthGraph client with Redis caching."""

    def __init__(self, redis_url: str = "redis://localhost:6379", cache_ttl: int = 3600, **kwargs):
        super().__init__(**kwargs)
        self.redis = redis.from_url(redis_url)
        self.cache_ttl = cache_ttl

    def verify(self, claim: str, **kwargs) -> Optional[dict]:
        """Verify with Redis caching."""
        cache_key = self._cache_key(claim, kwargs)

        # Check cache
        cached = self.redis.get(cache_key)
        if cached:
            print("Cache hit!")
            return json.loads(cached)

        # Call API
        result = super().verify(claim, **kwargs)

        # Cache result
        if result:
            self.redis.setex(
                cache_key,
                self.cache_ttl,
                json.dumps(result)
            )

        return result

    def _cache_key(self, claim: str, params: dict) -> str:
        """Generate cache key."""
        key_data = {"claim": claim, **params}
        key_str = json.dumps(key_data, sort_keys=True)
        return f"truthgraph:verify:{hashlib.sha256(key_str.encode()).hexdigest()}"


# Usage
client = RedisCachedClient(
    redis_url="redis://localhost:6379",
    cache_ttl=3600  # 1 hour
)

result1 = client.verify("The Earth is round")  # API call
result2 = client.verify("The Earth is round")  # Cache hit
```

### File-Based Caching

```python
"""File-based caching for offline use."""

import json
import hashlib
from pathlib import Path


class FileCachedClient(TruthGraphClient):
    """TruthGraph client with file-based caching."""

    def __init__(self, cache_dir: str = ".truthgraph_cache", **kwargs):
        super().__init__(**kwargs)
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)

    def verify(self, claim: str, **kwargs) -> Optional[dict]:
        """Verify with file caching."""
        cache_file = self._cache_file(claim, kwargs)

        # Check cache
        if cache_file.exists():
            print(f"Cache hit: {cache_file}")
            return json.loads(cache_file.read_text())

        # Call API
        result = super().verify(claim, **kwargs)

        # Cache result
        if result:
            cache_file.write_text(json.dumps(result, indent=2))

        return result

    def _cache_file(self, claim: str, params: dict) -> Path:
        """Generate cache file path."""
        key_data = {"claim": claim, **params}
        key_str = json.dumps(key_data, sort_keys=True)
        hash_key = hashlib.sha256(key_str.encode()).hexdigest()
        return self.cache_dir / f"{hash_key}.json"


# Usage
client = FileCachedClient(cache_dir=".cache")
result = client.verify("The Earth is round")
```

## Performance Monitoring

### Metrics Collection

```python
"""Collect performance metrics."""

import time
from dataclasses import dataclass
from typing import List


@dataclass
class VerificationMetrics:
    """Metrics for verification request."""
    claim: str
    duration_ms: float
    verdict: str
    confidence: float
    evidence_count: int
    timestamp: float


class MetricsCollector:
    """Collect and analyze metrics."""

    def __init__(self):
        self.metrics: List[VerificationMetrics] = []

    def record(self, claim: str, result: dict, duration_ms: float):
        """Record verification metrics."""
        metric = VerificationMetrics(
            claim=claim,
            duration_ms=duration_ms,
            verdict=result['verdict'],
            confidence=result['confidence'],
            evidence_count=len(result['evidence']),
            timestamp=time.time()
        )
        self.metrics.append(metric)

    def summary(self) -> dict:
        """Get metrics summary."""
        if not self.metrics:
            return {}

        durations = [m.duration_ms for m in self.metrics]
        confidences = [m.confidence for m in self.metrics]

        return {
            "total_requests": len(self.metrics),
            "avg_duration_ms": sum(durations) / len(durations),
            "max_duration_ms": max(durations),
            "min_duration_ms": min(durations),
            "avg_confidence": sum(confidences) / len(confidences),
            "verdict_distribution": self._verdict_distribution()
        }

    def _verdict_distribution(self) -> dict:
        """Get verdict distribution."""
        from collections import Counter
        verdicts = [m.verdict for m in self.metrics]
        return dict(Counter(verdicts))


# Usage
collector = MetricsCollector()

for claim in claims:
    start = time.time()
    result = client.verify(claim)
    duration = (time.time() - start) * 1000

    collector.record(claim, result, duration)

print(collector.summary())
```

## Next Steps

Continue your learning:

1. **Performance Optimization**: Tune for production
   - See [Performance Guide](performance.md)

2. **Production Deployment**: Deploy TruthGraph
   - See [Deployment Guide](deployment.md)

3. **Code Examples**: Working implementations
   - See [examples/batch_verification.py](examples/batch_verification.py)
   - See [examples/custom_config.py](examples/custom_config.py)

## Summary

You've learned:
- Batch processing strategies (sequential, concurrent, queue-based)
- Custom configuration (environment, files)
- Evidence corpus management
- Advanced caching (Redis, file-based)
- Performance monitoring and metrics collection

Continue to [Performance Guide](performance.md) for optimization techniques.
