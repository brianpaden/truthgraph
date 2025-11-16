# Basic Usage Guide

**Learning Objectives:**
- Verify single claims
- Interpret verdicts and confidence scores
- Analyze evidence items
- Adjust search parameters
- Handle rate limits

## Prerequisites

- TruthGraph running locally (see [Getting Started](getting_started.md))
- Evidence data loaded (`task data:seed`)
- Basic understanding of HTTP/REST APIs

## Single Claim Verification

### Simple Verification

The simplest way to verify a claim:

```bash
curl -X POST "http://localhost:8000/api/v1/verify" \
  -H "Content-Type: application/json" \
  -d '{"claim": "Water boils at 100 degrees Celsius"}'
```

**Python equivalent:**

```python
import httpx

response = httpx.post(
    "http://localhost:8000/api/v1/verify",
    json={"claim": "Water boils at 100 degrees Celsius"}
)

result = response.json()
print(f"Verdict: {result['verdict']}")
```

### With Parameters

Customize the verification with optional parameters:

```bash
curl -X POST "http://localhost:8000/api/v1/verify" \
  -H "Content-Type: application/json" \
  -d '{
    "claim": "Water boils at 100 degrees Celsius",
    "max_evidence": 10,
    "confidence_threshold": 0.75,
    "search_mode": "hybrid"
  }'
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `claim` | string | required | Claim text to verify |
| `max_evidence` | integer | 10 | Maximum evidence items (1-50) |
| `confidence_threshold` | float | 0.7 | Minimum confidence for verdict (0.0-1.0) |
| `search_mode` | string | "hybrid" | Search mode: `hybrid`, `vector`, or `keyword` |
| `tenant_id` | string | "default" | Tenant identifier for multi-tenancy |

## Interpreting Results

### Verdict Types

**SUPPORTED** - Claim is likely true:

```json
{
  "verdict": "SUPPORTED",
  "confidence": 0.91,
  "explanation": "The claim is strongly supported by scientific evidence with high confidence."
}
```

**Indicators:**
- Multiple evidence items with `entailment` label
- High NLI confidence scores (>0.8)
- High semantic similarity (>0.7)

**REFUTED** - Claim is likely false:

```json
{
  "verdict": "REFUTED",
  "confidence": 0.87,
  "explanation": "The claim contradicts established scientific evidence."
}
```

**Indicators:**
- Evidence items with `contradiction` label
- High contradiction confidence
- Conflicting factual information

**INSUFFICIENT** - Not enough evidence:

```json
{
  "verdict": "INSUFFICIENT",
  "confidence": 0.45,
  "explanation": "Insufficient evidence found to verify this claim."
}
```

**Indicators:**
- Low confidence scores (<0.7)
- Mostly `neutral` NLI labels
- Low semantic similarity
- Conflicting evidence (both support and refute)

### Confidence Scores

Confidence ranges and meanings:

| Range | Interpretation | Action |
|-------|----------------|--------|
| 0.9-1.0 | Very high confidence | Verdict is highly reliable |
| 0.8-0.9 | High confidence | Verdict is reliable |
| 0.7-0.8 | Moderate confidence | Verdict is likely correct |
| 0.5-0.7 | Low confidence | Further investigation needed |
| 0.0-0.5 | Very low confidence | Verdict is uncertain |

**Example:**

```python
result = verify_claim("The Earth is flat")

if result['confidence'] >= 0.8:
    print(f"High confidence: {result['verdict']}")
elif result['confidence'] >= 0.6:
    print(f"Moderate confidence: {result['verdict']}")
else:
    print(f"Low confidence, needs review: {result['verdict']}")
```

### Evidence Analysis

Each evidence item contains:

```json
{
  "evidence_id": "123e4567-e89b-12d3-a456-426614174000",
  "content": "Water boils at 100°C at standard atmospheric pressure (1 atm)...",
  "source_url": "https://example.com/chemistry",
  "nli_label": "entailment",
  "nli_confidence": 0.94,
  "similarity": 0.88
}
```

**NLI Labels:**

- **entailment**: Evidence supports the claim
- **contradiction**: Evidence refutes the claim
- **neutral**: Evidence is related but doesn't support or refute

**Reading Evidence:**

```python
for evidence in result['evidence']:
    label = evidence['nli_label']
    conf = evidence['nli_confidence']
    sim = evidence['similarity']

    if label == 'entailment' and conf > 0.8:
        print(f"✓ Strong support: {evidence['content'][:100]}")
    elif label == 'contradiction' and conf > 0.8:
        print(f"✗ Strong refutation: {evidence['content'][:100]}")
    else:
        print(f"~ Neutral/weak: {evidence['content'][:100]}")
```

## Search Modes

### Hybrid Search (Default)

Combines vector similarity and keyword matching:

```python
response = httpx.post(
    "http://localhost:8000/api/v1/verify",
    json={
        "claim": "Climate change affects polar ice caps",
        "search_mode": "hybrid"  # Default
    }
)
```

**Best for:**
- General claims
- Natural language queries
- Balance of semantic and keyword relevance

### Vector Search

Pure semantic similarity search:

```python
response = httpx.post(
    "http://localhost:8000/api/v1/verify",
    json={
        "claim": "Global warming impacts Arctic ice",
        "search_mode": "vector"
    }
)
```

**Best for:**
- Paraphrased claims
- Conceptual similarity
- When exact keywords don't matter

### Keyword Search

Traditional keyword-based search:

```python
response = httpx.post(
    "http://localhost:8000/api/v1/verify",
    json={
        "claim": "Paris climate agreement 2015",
        "search_mode": "keyword"
    }
)
```

**Best for:**
- Specific terms or names
- Exact phrase matching
- When semantic similarity is less important

## Adjusting Parameters

### Evidence Count

Control how many evidence items to retrieve:

```python
# Few items - faster, less comprehensive
response = httpx.post(
    "http://localhost:8000/api/v1/verify",
    json={"claim": "...", "max_evidence": 3}
)

# More items - slower, more comprehensive
response = httpx.post(
    "http://localhost:8000/api/v1/verify",
    json={"claim": "...", "max_evidence": 20}
)
```

**Guidelines:**
- **3-5 items**: Quick checks, simple claims
- **10-15 items**: Default, balanced approach
- **20-50 items**: Complex claims, thorough analysis

**Trade-offs:**
- More evidence = Higher latency (more NLI inference)
- More evidence = Better coverage of perspectives
- More evidence = Higher chance of conflicting signals

### Confidence Threshold

Set minimum confidence for verdict:

```python
# Strict threshold - only high-confidence verdicts
response = httpx.post(
    "http://localhost:8000/api/v1/verify",
    json={
        "claim": "...",
        "confidence_threshold": 0.85
    }
)
# Result: verdict only if confidence >= 0.85
# Otherwise: "INSUFFICIENT"

# Lenient threshold - accept lower confidence
response = httpx.post(
    "http://localhost:8000/api/v1/verify",
    json={
        "claim": "...",
        "confidence_threshold": 0.6
    }
)
# Result: verdict if confidence >= 0.6
```

**Recommendations:**
- **0.8-0.9**: High-stakes decisions
- **0.7-0.8**: General use (default)
- **0.6-0.7**: Exploratory analysis
- **<0.6**: Not recommended

## Rate Limit Handling

The API enforces rate limits to prevent abuse:

### Rate Limits by Endpoint

| Endpoint | Limit | Notes |
|----------|-------|-------|
| `/api/v1/verify` | 5/minute | Most expensive operation |
| `/api/v1/embed` | 10/minute | Embedding generation |
| `/api/v1/search` | 20/minute | Evidence retrieval |
| `/api/v1/nli` | 10/minute | Single NLI inference |

### Checking Rate Limits

Response headers include rate limit information:

```python
response = httpx.post("http://localhost:8000/api/v1/verify", json={...})

limit = response.headers.get('X-RateLimit-Limit')
remaining = response.headers.get('X-RateLimit-Remaining')
reset = response.headers.get('X-RateLimit-Reset')

print(f"Limit: {limit}/min, Remaining: {remaining}, Resets: {reset}")
```

### Handling 429 Errors

When rate limited, the API returns HTTP 429:

```python
import time
import httpx

def verify_with_retry(claim, max_retries=3):
    """Verify claim with automatic retry on rate limit."""
    for attempt in range(max_retries):
        response = httpx.post(
            "http://localhost:8000/api/v1/verify",
            json={"claim": claim}
        )

        if response.status_code == 200:
            return response.json()

        elif response.status_code == 429:
            # Rate limited - wait and retry
            retry_after = int(response.headers.get('Retry-After', 60))
            print(f"Rate limited. Waiting {retry_after}s...")
            time.sleep(retry_after)
            continue

        else:
            response.raise_for_status()

    raise Exception(f"Failed after {max_retries} retries")
```

### Best Practices

1. **Check remaining requests** before making calls:

```python
def check_rate_limit():
    """Check rate limit status."""
    response = httpx.get("http://localhost:8000/health")
    remaining = response.headers.get('X-RateLimit-Remaining')

    if remaining and int(remaining) < 2:
        print("Close to rate limit!")
        return False
    return True
```

2. **Implement exponential backoff**:

```python
import time

def verify_with_backoff(claim):
    """Verify with exponential backoff."""
    delay = 1
    max_delay = 60

    while delay <= max_delay:
        try:
            response = httpx.post(
                "http://localhost:8000/api/v1/verify",
                json={"claim": claim}
            )

            if response.status_code == 200:
                return response.json()
            elif response.status_code == 429:
                time.sleep(delay)
                delay *= 2  # Exponential backoff
            else:
                response.raise_for_status()

        except Exception as e:
            print(f"Error: {e}")
            time.sleep(delay)
            delay *= 2

    raise Exception("Max retries exceeded")
```

3. **Batch requests when possible**:

Instead of verifying claims one-by-one, batch them:

```python
# Don't do this (hits rate limit quickly):
for claim in claims:
    verify_claim(claim)  # 5/min limit

# Do this instead (see batch_verification.py example):
# Process claims in controlled batches with delays
```

## Error Handling

### Validation Errors (422)

```python
try:
    response = httpx.post(
        "http://localhost:8000/api/v1/verify",
        json={"claim": ""}  # Empty claim
    )
    response.raise_for_status()
except httpx.HTTPStatusError as e:
    if e.response.status_code == 422:
        errors = e.response.json()['detail']
        for error in errors:
            print(f"Field: {error['loc']}")
            print(f"Error: {error['msg']}")
```

### Not Found Errors (404)

```python
claim_id = "non-existent-id"
response = httpx.get(f"http://localhost:8000/api/v1/claims/{claim_id}")

if response.status_code == 404:
    print("Claim not found")
else:
    claim = response.json()
```

### Server Errors (500)

```python
try:
    response = httpx.post("http://localhost:8000/api/v1/verify", json={...})
    response.raise_for_status()
except httpx.HTTPStatusError as e:
    if e.response.status_code == 500:
        print("Server error - check health endpoint")
        health = httpx.get("http://localhost:8000/health").json()
        print(f"System status: {health['status']}")
```

## Complete Example

Here's a complete example combining best practices:

```python
"""Complete example: Verify claim with error handling and rate limiting."""

import time
import httpx
from typing import Optional

BASE_URL = "http://localhost:8000"

def verify_claim(
    claim: str,
    max_evidence: int = 10,
    confidence_threshold: float = 0.7,
    max_retries: int = 3
) -> Optional[dict]:
    """
    Verify a claim with automatic retry and error handling.

    Args:
        claim: Claim text to verify
        max_evidence: Maximum evidence items to retrieve
        confidence_threshold: Minimum confidence for verdict
        max_retries: Maximum retry attempts on rate limit

    Returns:
        Verification result dict or None on failure
    """
    request_data = {
        "claim": claim,
        "max_evidence": max_evidence,
        "confidence_threshold": confidence_threshold
    }

    for attempt in range(max_retries):
        try:
            response = httpx.post(
                f"{BASE_URL}/api/v1/verify",
                json=request_data,
                timeout=30.0
            )

            # Success
            if response.status_code == 200:
                return response.json()

            # Rate limited - retry
            elif response.status_code == 429:
                retry_after = int(response.headers.get('Retry-After', 60))
                print(f"Rate limited. Retry in {retry_after}s (attempt {attempt + 1}/{max_retries})")
                time.sleep(retry_after)
                continue

            # Validation error
            elif response.status_code == 422:
                errors = response.json()
                print(f"Validation error: {errors}")
                return None

            # Server error
            elif response.status_code >= 500:
                print(f"Server error: {response.status_code}")
                if attempt < max_retries - 1:
                    time.sleep(5)
                    continue
                return None

            # Other errors
            else:
                print(f"Unexpected error: {response.status_code}")
                return None

        except httpx.TimeoutException:
            print(f"Request timeout (attempt {attempt + 1}/{max_retries})")
            if attempt < max_retries - 1:
                time.sleep(5)
                continue
            return None

        except Exception as e:
            print(f"Error: {e}")
            return None

    print("Max retries exceeded")
    return None


# Example usage
if __name__ == "__main__":
    claims = [
        "The Earth orbits the Sun",
        "Water boils at 100°C at sea level",
        "Python is a programming language"
    ]

    for claim in claims:
        print(f"\nVerifying: {claim}")
        result = verify_claim(claim)

        if result:
            print(f"  Verdict: {result['verdict']}")
            print(f"  Confidence: {result['confidence']:.2%}")
            print(f"  Evidence: {len(result['evidence'])} items")
        else:
            print("  Verification failed")

        # Rate limit safety delay
        time.sleep(1)
```

## Next Steps

Now that you understand basic usage, explore:

1. **Integration Guide**: Integrate TruthGraph into your application
   - See [Integration Tutorial](integration.md)

2. **Advanced Usage**: Custom models, batch processing, caching
   - See [Advanced Usage](advanced_usage.md)

3. **Performance Tuning**: Optimize for speed and throughput
   - See [Performance Guide](performance.md)

4. **Code Examples**: Production-ready code samples
   - See [examples/simple_verification.py](examples/simple_verification.py)
   - See [examples/batch_verification.py](examples/batch_verification.py)

## Summary

You've learned:
- Single claim verification with parameters
- Interpreting verdicts, confidence, and evidence
- Using different search modes
- Adjusting parameters for your use case
- Handling rate limits and errors
- Production-ready verification patterns

Continue to [Integration Guide](integration.md) to learn how to integrate TruthGraph into your application.
