# Integration Guide

**Learning Objectives:**
- Integrate TruthGraph into Python applications
- Integrate TruthGraph into JavaScript/Node.js applications
- Handle authentication and errors
- Implement async patterns
- Monitor system health
- Cache verification results

## Prerequisites

- TruthGraph API running (see [Getting Started](getting_started.md))
- Understanding of REST APIs
- Programming knowledge (Python or JavaScript)

## Python Integration

### Installation

Install required dependencies:

```bash
# For synchronous requests
pip install httpx

# For async requests (recommended)
pip install httpx asyncio

# For requests library (alternative)
pip install requests
```

### Basic Client

Create a reusable client class:

```python
"""TruthGraph API client for Python applications."""

import time
from typing import Optional, List, Dict, Any
import httpx


class TruthGraphClient:
    """Client for TruthGraph fact-checking API.

    Example:
        >>> client = TruthGraphClient("http://localhost:8000")
        >>> result = client.verify("The Earth is round")
        >>> print(result['verdict'])
        'SUPPORTED'
    """

    def __init__(
        self,
        base_url: str = "http://localhost:8000",
        timeout: float = 30.0,
        max_retries: int = 3
    ):
        """Initialize TruthGraph client.

        Args:
            base_url: Base URL of TruthGraph API
            timeout: Request timeout in seconds
            max_retries: Maximum retry attempts on rate limit
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.max_retries = max_retries
        self.client = httpx.Client(timeout=timeout)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.client.close()

    def verify(
        self,
        claim: str,
        max_evidence: int = 10,
        confidence_threshold: float = 0.7,
        search_mode: str = "hybrid"
    ) -> Optional[Dict[str, Any]]:
        """Verify a claim.

        Args:
            claim: Claim text to verify
            max_evidence: Maximum evidence items (1-50)
            confidence_threshold: Minimum confidence (0.0-1.0)
            search_mode: Search mode (hybrid, vector, keyword)

        Returns:
            Verification result dict or None on failure

        Example:
            >>> result = client.verify("Water boils at 100°C")
            >>> print(f"Verdict: {result['verdict']}")
        """
        request_data = {
            "claim": claim,
            "max_evidence": max_evidence,
            "confidence_threshold": confidence_threshold,
            "search_mode": search_mode
        }

        return self._request_with_retry(
            "POST",
            "/api/v1/verify",
            json=request_data
        )

    def search_evidence(
        self,
        query: str,
        limit: int = 10,
        mode: str = "hybrid",
        min_similarity: float = 0.0
    ) -> Optional[Dict[str, Any]]:
        """Search for evidence.

        Args:
            query: Search query text
            limit: Maximum results (1-100)
            mode: Search mode (hybrid, vector, keyword)
            min_similarity: Minimum similarity threshold (0.0-1.0)

        Returns:
            Search results dict or None on failure
        """
        request_data = {
            "query": query,
            "limit": limit,
            "mode": mode,
            "min_similarity": min_similarity
        }

        return self._request_with_retry(
            "POST",
            "/api/v1/search",
            json=request_data
        )

    def get_health(self) -> Optional[Dict[str, Any]]:
        """Get system health status.

        Returns:
            Health status dict or None on failure
        """
        return self._request_with_retry("GET", "/health")

    def _request_with_retry(
        self,
        method: str,
        path: str,
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        """Make request with automatic retry on rate limit.

        Args:
            method: HTTP method (GET, POST, etc.)
            path: API path
            **kwargs: Additional request parameters

        Returns:
            Response JSON or None on failure
        """
        url = f"{self.base_url}{path}"

        for attempt in range(self.max_retries):
            try:
                response = self.client.request(method, url, **kwargs)

                # Success
                if response.status_code == 200:
                    return response.json()

                # Rate limited - retry
                elif response.status_code == 429:
                    retry_after = int(response.headers.get('Retry-After', 60))
                    if attempt < self.max_retries - 1:
                        time.sleep(retry_after)
                        continue
                    return None

                # Other errors
                else:
                    response.raise_for_status()

            except httpx.HTTPStatusError as e:
                print(f"HTTP error: {e}")
                return None
            except Exception as e:
                print(f"Request error: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue
                return None

        return None


# Example usage
if __name__ == "__main__":
    with TruthGraphClient() as client:
        # Check health
        health = client.get_health()
        print(f"System status: {health['status']}")

        # Verify claim
        result = client.verify("The Earth orbits the Sun")
        print(f"Verdict: {result['verdict']}")
        print(f"Confidence: {result['confidence']:.2%}")
```

### Async Client

For high-performance applications, use async:

```python
"""Async TruthGraph client for Python applications."""

import asyncio
from typing import Optional, List, Dict, Any
import httpx


class AsyncTruthGraphClient:
    """Async client for TruthGraph API.

    Example:
        >>> async with AsyncTruthGraphClient() as client:
        ...     result = await client.verify("The Earth is round")
        ...     print(result['verdict'])
    """

    def __init__(
        self,
        base_url: str = "http://localhost:8000",
        timeout: float = 30.0,
        max_retries: int = 3
    ):
        """Initialize async TruthGraph client."""
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.max_retries = max_retries
        self.client = httpx.AsyncClient(timeout=timeout)

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        await self.client.aclose()

    async def verify(
        self,
        claim: str,
        max_evidence: int = 10,
        confidence_threshold: float = 0.7
    ) -> Optional[Dict[str, Any]]:
        """Verify a claim asynchronously."""
        request_data = {
            "claim": claim,
            "max_evidence": max_evidence,
            "confidence_threshold": confidence_threshold
        }

        return await self._request_with_retry(
            "POST",
            "/api/v1/verify",
            json=request_data
        )

    async def verify_batch(
        self,
        claims: List[str],
        max_concurrent: int = 5
    ) -> List[Optional[Dict[str, Any]]]:
        """Verify multiple claims concurrently.

        Args:
            claims: List of claims to verify
            max_concurrent: Maximum concurrent requests

        Returns:
            List of verification results
        """
        semaphore = asyncio.Semaphore(max_concurrent)

        async def verify_with_semaphore(claim: str):
            async with semaphore:
                return await self.verify(claim)

        tasks = [verify_with_semaphore(claim) for claim in claims]
        return await asyncio.gather(*tasks)

    async def _request_with_retry(
        self,
        method: str,
        path: str,
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        """Make async request with retry."""
        url = f"{self.base_url}{path}"

        for attempt in range(self.max_retries):
            try:
                response = await self.client.request(method, url, **kwargs)

                if response.status_code == 200:
                    return response.json()

                elif response.status_code == 429:
                    retry_after = int(response.headers.get('Retry-After', 60))
                    if attempt < self.max_retries - 1:
                        await asyncio.sleep(retry_after)
                        continue
                    return None

                else:
                    response.raise_for_status()

            except Exception as e:
                print(f"Request error: {e}")
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(2 ** attempt)
                    continue
                return None

        return None


# Example usage
async def main():
    async with AsyncTruthGraphClient() as client:
        # Verify single claim
        result = await client.verify("The Earth is round")
        print(f"Verdict: {result['verdict']}")

        # Verify multiple claims concurrently
        claims = [
            "Water boils at 100°C",
            "Python is a programming language",
            "The sky is blue"
        ]
        results = await client.verify_batch(claims)

        for claim, result in zip(claims, results):
            if result:
                print(f"{claim}: {result['verdict']}")


if __name__ == "__main__":
    asyncio.run(main())
```

## JavaScript/Node.js Integration

### Installation

```bash
# Using npm
npm install node-fetch

# Or using yarn
yarn add node-fetch
```

### Basic Client

```javascript
/**
 * TruthGraph API client for JavaScript/Node.js applications.
 */

class TruthGraphClient {
  /**
   * Initialize TruthGraph client.
   *
   * @param {string} baseUrl - Base URL of TruthGraph API
   * @param {number} timeout - Request timeout in milliseconds
   * @param {number} maxRetries - Maximum retry attempts
   */
  constructor(
    baseUrl = 'http://localhost:8000',
    timeout = 30000,
    maxRetries = 3
  ) {
    this.baseUrl = baseUrl.replace(/\/$/, '');
    this.timeout = timeout;
    this.maxRetries = maxRetries;
  }

  /**
   * Verify a claim.
   *
   * @param {string} claim - Claim text to verify
   * @param {Object} options - Verification options
   * @returns {Promise<Object>} Verification result
   */
  async verify(claim, options = {}) {
    const {
      maxEvidence = 10,
      confidenceThreshold = 0.7,
      searchMode = 'hybrid'
    } = options;

    const requestData = {
      claim,
      max_evidence: maxEvidence,
      confidence_threshold: confidenceThreshold,
      search_mode: searchMode
    };

    return this._requestWithRetry('POST', '/api/v1/verify', requestData);
  }

  /**
   * Search for evidence.
   *
   * @param {string} query - Search query
   * @param {Object} options - Search options
   * @returns {Promise<Object>} Search results
   */
  async searchEvidence(query, options = {}) {
    const {
      limit = 10,
      mode = 'hybrid',
      minSimilarity = 0.0
    } = options;

    const requestData = {
      query,
      limit,
      mode,
      min_similarity: minSimilarity
    };

    return this._requestWithRetry('POST', '/api/v1/search', requestData);
  }

  /**
   * Get system health status.
   *
   * @returns {Promise<Object>} Health status
   */
  async getHealth() {
    return this._requestWithRetry('GET', '/health');
  }

  /**
   * Make request with automatic retry on rate limit.
   *
   * @private
   */
  async _requestWithRetry(method, path, body = null) {
    const url = `${this.baseUrl}${path}`;

    for (let attempt = 0; attempt < this.maxRetries; attempt++) {
      try {
        const options = {
          method,
          headers: { 'Content-Type': 'application/json' },
          signal: AbortSignal.timeout(this.timeout)
        };

        if (body) {
          options.body = JSON.stringify(body);
        }

        const response = await fetch(url, options);

        // Success
        if (response.ok) {
          return await response.json();
        }

        // Rate limited - retry
        if (response.status === 429) {
          const retryAfter = parseInt(response.headers.get('Retry-After') || '60');
          if (attempt < this.maxRetries - 1) {
            await this._sleep(retryAfter * 1000);
            continue;
          }
          throw new Error('Rate limit exceeded');
        }

        // Other errors
        const error = await response.json();
        throw new Error(`HTTP ${response.status}: ${error.detail || error.error}`);

      } catch (error) {
        if (attempt < this.maxRetries - 1 && error.name !== 'AbortError') {
          await this._sleep(Math.pow(2, attempt) * 1000);
          continue;
        }
        throw error;
      }
    }
  }

  /**
   * Sleep helper.
   *
   * @private
   */
  _sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
  }
}

// Export for module usage
if (typeof module !== 'undefined' && module.exports) {
  module.exports = TruthGraphClient;
}

// Example usage
async function main() {
  const client = new TruthGraphClient();

  // Check health
  const health = await client.getHealth();
  console.log(`System status: ${health.status}`);

  // Verify claim
  const result = await client.verify('The Earth orbits the Sun');
  console.log(`Verdict: ${result.verdict}`);
  console.log(`Confidence: ${(result.confidence * 100).toFixed(1)}%`);
}

// Run if executed directly
if (typeof require !== 'undefined' && require.main === module) {
  main().catch(console.error);
}
```

### React Integration

Example React hook for TruthGraph:

```javascript
import { useState, useCallback } from 'react';

/**
 * React hook for TruthGraph API integration.
 */
export function useTruthGraph(baseUrl = 'http://localhost:8000') {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const verify = useCallback(async (claim, options = {}) => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch(`${baseUrl}/api/v1/verify`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          claim,
          max_evidence: options.maxEvidence || 10,
          confidence_threshold: options.confidenceThreshold || 0.7
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }

      const result = await response.json();
      setLoading(false);
      return result;

    } catch (err) {
      setError(err.message);
      setLoading(false);
      return null;
    }
  }, [baseUrl]);

  return { verify, loading, error };
}

// Example component usage
function ClaimVerifier() {
  const { verify, loading, error } = useTruthGraph();
  const [result, setResult] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    const claim = e.target.claim.value;
    const result = await verify(claim);
    setResult(result);
  };

  return (
    <form onSubmit={handleSubmit}>
      <input name="claim" placeholder="Enter claim to verify" />
      <button type="submit" disabled={loading}>
        {loading ? 'Verifying...' : 'Verify'}
      </button>

      {error && <div className="error">{error}</div>}

      {result && (
        <div className="result">
          <h3>Verdict: {result.verdict}</h3>
          <p>Confidence: {(result.confidence * 100).toFixed(1)}%</p>
        </div>
      )}
    </form>
  );
}
```

## Error Handling

### Common Errors

**Validation Error (422):**

```python
try:
    result = client.verify("")  # Empty claim
except httpx.HTTPStatusError as e:
    if e.response.status_code == 422:
        errors = e.response.json()['detail']
        for error in errors:
            print(f"Validation error in {error['loc']}: {error['msg']}")
```

**Rate Limit Error (429):**

```python
try:
    result = client.verify(claim)
except httpx.HTTPStatusError as e:
    if e.response.status_code == 429:
        retry_after = e.response.headers.get('Retry-After')
        print(f"Rate limited. Retry after {retry_after} seconds")
```

**Server Error (500):**

```python
try:
    result = client.verify(claim)
except httpx.HTTPStatusError as e:
    if e.response.status_code >= 500:
        # Check system health
        health = client.get_health()
        if health['status'] != 'healthy':
            print("System is experiencing issues")
```

## Caching Results

Implement caching to reduce API calls:

```python
"""Caching wrapper for TruthGraph client."""

from functools import lru_cache
import hashlib
import json


class CachedTruthGraphClient(TruthGraphClient):
    """TruthGraph client with caching support."""

    def __init__(self, *args, cache_size: int = 128, **kwargs):
        super().__init__(*args, **kwargs)
        self.cache_size = cache_size

    def verify(self, claim: str, **kwargs) -> Optional[Dict[str, Any]]:
        """Verify claim with caching."""
        # Create cache key from claim and params
        cache_key = self._create_cache_key(claim, kwargs)

        # Check cache
        result = self._get_from_cache(cache_key)
        if result:
            return result

        # Call API
        result = super().verify(claim, **kwargs)

        # Store in cache
        if result:
            self._store_in_cache(cache_key, result)

        return result

    def _create_cache_key(self, claim: str, params: dict) -> str:
        """Create cache key from claim and parameters."""
        key_data = {"claim": claim, **params}
        key_str = json.dumps(key_data, sort_keys=True)
        return hashlib.sha256(key_str.encode()).hexdigest()

    @lru_cache(maxsize=128)
    def _get_from_cache(self, key: str) -> Optional[dict]:
        """Get result from cache."""
        # Implement your caching logic (Redis, file, etc.)
        return None

    def _store_in_cache(self, key: str, result: dict):
        """Store result in cache."""
        # Implement your caching logic
        pass
```

## Health Monitoring

Monitor system health before making requests:

```python
"""Health monitoring integration."""

import time


class HealthAwareTruthGraphClient(TruthGraphClient):
    """Client with health monitoring."""

    def __init__(self, *args, health_check_interval: int = 60, **kwargs):
        super().__init__(*args, **kwargs)
        self.health_check_interval = health_check_interval
        self.last_health_check = 0
        self.is_healthy = True

    def verify(self, *args, **kwargs):
        """Verify with health check."""
        # Check health periodically
        if time.time() - self.last_health_check > self.health_check_interval:
            self._check_health()

        if not self.is_healthy:
            raise Exception("System is not healthy")

        return super().verify(*args, **kwargs)

    def _check_health(self):
        """Check system health."""
        try:
            health = self.get_health()
            self.is_healthy = health and health['status'] == 'healthy'
            self.last_health_check = time.time()
        except Exception:
            self.is_healthy = False
```

## Next Steps

Now that you understand integration patterns:

1. **Advanced Usage**: Custom models, batch processing
   - See [Advanced Usage](advanced_usage.md)

2. **Performance Optimization**: Optimize for speed
   - See [Performance Guide](performance.md)

3. **Production Deployment**: Deploy to production
   - See [Deployment Guide](deployment.md)

4. **Code Examples**: Complete integration examples
   - See [examples/api_integration.py](examples/api_integration.py)
   - See [examples/async_verification.py](examples/async_verification.py)

## Summary

You've learned to:
- Create reusable API clients in Python and JavaScript
- Implement async patterns for high performance
- Handle errors and rate limits gracefully
- Cache results to reduce API calls
- Monitor system health
- Integrate TruthGraph into web applications

Continue to [Advanced Usage](advanced_usage.md) for advanced patterns and customization.
