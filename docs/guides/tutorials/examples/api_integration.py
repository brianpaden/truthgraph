"""Complete API Integration Example.

This example demonstrates a production-ready TruthGraph client with:
- Comprehensive error handling
- Automatic retries with exponential backoff
- Rate limit management
- Health monitoring
- Caching support
- Logging

Requirements:
    pip install httpx

Usage:
    from api_integration import TruthGraphClient

    client = TruthGraphClient()
    result = client.verify("The Earth is round")
    print(result['verdict'])

Author: TruthGraph Team
License: MIT
"""

import time
import logging
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from datetime import datetime, timedelta
import httpx


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class ClientConfig:
    """Configuration for TruthGraph client."""
    base_url: str = "http://localhost:8000"
    timeout: float = 30.0
    max_retries: int = 3
    retry_backoff: float = 2.0
    health_check_interval: int = 300  # seconds
    cache_enabled: bool = False
    cache_ttl: int = 3600  # seconds


class TruthGraphClient:
    """
    Production-ready TruthGraph API client.

    Features:
    - Automatic retry with exponential backoff
    - Rate limit handling
    - Health monitoring
    - Request/response logging
    - Optional caching
    - Comprehensive error handling

    Example:
        >>> client = TruthGraphClient()
        >>> result = client.verify("The Earth orbits the Sun")
        >>> print(f"Verdict: {result['verdict']}, Confidence: {result['confidence']:.2%}")
    """

    def __init__(self, config: Optional[ClientConfig] = None):
        """
        Initialize TruthGraph client.

        Args:
            config: Client configuration (uses defaults if None)
        """
        self.config = config or ClientConfig()
        self.client = httpx.Client(timeout=self.config.timeout)
        self.last_health_check: Optional[datetime] = None
        self.is_healthy = True
        self._cache: Dict[str, tuple] = {}  # Simple in-memory cache

        logger.info(f"TruthGraph client initialized for {self.config.base_url}")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def close(self):
        """Close the HTTP client."""
        self.client.close()

    def verify(
        self,
        claim: str,
        max_evidence: int = 10,
        confidence_threshold: float = 0.7,
        search_mode: str = "hybrid",
        use_cache: bool = True
    ) -> Optional[Dict[str, Any]]:
        """
        Verify a claim.

        Args:
            claim: Claim text to verify
            max_evidence: Maximum evidence items (1-50)
            confidence_threshold: Minimum confidence (0.0-1.0)
            search_mode: Search mode (hybrid, vector, keyword)
            use_cache: Use cached result if available

        Returns:
            Verification result dict or None on failure

        Example:
            >>> result = client.verify("Water boils at 100°C")
            >>> print(result['verdict'])  # SUPPORTED, REFUTED, or INSUFFICIENT
        """
        # Check health periodically
        self._check_health_if_needed()

        if not self.is_healthy:
            logger.warning("System is not healthy, verification may fail")

        # Check cache
        if use_cache and self.config.cache_enabled:
            cached = self._get_from_cache(claim)
            if cached:
                logger.info(f"Cache hit for claim: {claim[:50]}...")
                return cached

        # Prepare request
        request_data = {
            "claim": claim,
            "max_evidence": max_evidence,
            "confidence_threshold": confidence_threshold,
            "search_mode": search_mode
        }

        # Make request with retry
        result = self._request_with_retry(
            "POST",
            "/api/v1/verify",
            json=request_data
        )

        # Cache successful result
        if result and self.config.cache_enabled:
            self._store_in_cache(claim, result)

        return result

    def search_evidence(
        self,
        query: str,
        limit: int = 10,
        mode: str = "hybrid",
        min_similarity: float = 0.0
    ) -> Optional[Dict[str, Any]]:
        """
        Search for evidence.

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

    def generate_embeddings(
        self,
        texts: List[str],
        batch_size: int = 32
    ) -> Optional[Dict[str, Any]]:
        """
        Generate text embeddings.

        Args:
            texts: List of texts to embed
            batch_size: Batch size for processing

        Returns:
            Embeddings result dict or None on failure
        """
        if not texts:
            logger.error("Empty text list provided")
            return None

        request_data = {
            "texts": texts,
            "batch_size": batch_size
        }

        return self._request_with_retry(
            "POST",
            "/api/v1/embed",
            json=request_data
        )

    def nli_inference(
        self,
        premise: str,
        hypothesis: str
    ) -> Optional[Dict[str, Any]]:
        """
        Run Natural Language Inference.

        Args:
            premise: Premise text (evidence)
            hypothesis: Hypothesis text (claim)

        Returns:
            NLI result dict or None on failure
        """
        request_data = {
            "premise": premise,
            "hypothesis": hypothesis
        }

        return self._request_with_retry(
            "POST",
            "/api/v1/nli",
            json=request_data
        )

    def get_health(self) -> Optional[Dict[str, Any]]:
        """
        Get system health status.

        Returns:
            Health status dict or None on failure
        """
        try:
            response = self.client.get(f"{self.config.base_url}/health")
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return None

    def get_rate_limit_stats(self) -> Optional[Dict[str, Any]]:
        """
        Get rate limit statistics.

        Returns:
            Rate limit stats dict or None on failure
        """
        return self._request_with_retry("GET", "/rate-limit-stats")

    def _request_with_retry(
        self,
        method: str,
        path: str,
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        """
        Make HTTP request with automatic retry.

        Args:
            method: HTTP method (GET, POST, etc.)
            path: API path
            **kwargs: Additional request parameters

        Returns:
            Response JSON or None on failure
        """
        url = f"{self.config.base_url}{path}"
        delay = 1.0

        for attempt in range(self.config.max_retries):
            try:
                logger.debug(f"{method} {path} (attempt {attempt + 1}/{self.config.max_retries})")

                response = self.client.request(method, url, **kwargs)

                # Success
                if response.status_code == 200:
                    logger.info(f"{method} {path} succeeded")
                    return response.json()

                # Rate limited - retry with exponential backoff
                elif response.status_code == 429:
                    retry_after = int(response.headers.get('Retry-After', 60))
                    logger.warning(
                        f"Rate limited on {path}. Retry after {retry_after}s "
                        f"(attempt {attempt + 1}/{self.config.max_retries})"
                    )

                    if attempt < self.config.max_retries - 1:
                        time.sleep(retry_after)
                        continue
                    return None

                # Client error (4xx) - don't retry
                elif 400 <= response.status_code < 500:
                    logger.error(f"Client error {response.status_code}: {response.text}")
                    return None

                # Server error (5xx) - retry with backoff
                elif response.status_code >= 500:
                    logger.error(
                        f"Server error {response.status_code} on {path} "
                        f"(attempt {attempt + 1}/{self.config.max_retries})"
                    )

                    if attempt < self.config.max_retries - 1:
                        time.sleep(delay)
                        delay *= self.config.retry_backoff
                        continue
                    return None

            except httpx.TimeoutException:
                logger.error(f"Timeout on {path} (attempt {attempt + 1}/{self.config.max_retries})")
                if attempt < self.config.max_retries - 1:
                    time.sleep(delay)
                    delay *= self.config.retry_backoff
                    continue
                return None

            except httpx.RequestError as e:
                logger.error(f"Request error on {path}: {e}")
                if attempt < self.config.max_retries - 1:
                    time.sleep(delay)
                    delay *= self.config.retry_backoff
                    continue
                return None

            except Exception as e:
                logger.error(f"Unexpected error on {path}: {e}")
                return None

        logger.error(f"Max retries exceeded for {path}")
        return None

    def _check_health_if_needed(self):
        """Check health if interval has passed."""
        if self.last_health_check is None:
            self._update_health_status()
            return

        time_since_check = (datetime.now() - self.last_health_check).total_seconds()
        if time_since_check >= self.config.health_check_interval:
            self._update_health_status()

    def _update_health_status(self):
        """Update health status."""
        health = self.get_health()
        if health:
            self.is_healthy = health.get('status') == 'healthy'
            self.last_health_check = datetime.now()

            if not self.is_healthy:
                logger.warning(f"System health degraded: {health.get('status')}")
        else:
            self.is_healthy = False
            logger.error("Health check failed")

    def _get_from_cache(self, claim: str) -> Optional[Dict[str, Any]]:
        """Get result from cache if not expired."""
        if claim in self._cache:
            result, timestamp = self._cache[claim]
            age = (datetime.now() - timestamp).total_seconds()

            if age < self.config.cache_ttl:
                return result
            else:
                # Remove expired entry
                del self._cache[claim]

        return None

    def _store_in_cache(self, claim: str, result: Dict[str, Any]):
        """Store result in cache."""
        self._cache[claim] = (result, datetime.now())


def main():
    """Example usage of TruthGraphClient."""
    print("\n" + "=" * 80)
    print("TruthGraph API Integration Example")
    print("=" * 80)

    # Create client with custom config
    config = ClientConfig(
        base_url="http://localhost:8000",
        timeout=30.0,
        max_retries=3,
        cache_enabled=True,
        cache_ttl=3600
    )

    with TruthGraphClient(config) as client:
        # Check health
        print("\n1. Checking system health...")
        health = client.get_health()
        if health:
            print(f"   Status: {health['status']}")
            print(f"   Version: {health['version']}")

        # Verify claim
        print("\n2. Verifying claim...")
        claim = "The Earth orbits around the Sun"
        result = client.verify(claim)

        if result:
            print(f"   Claim: {claim}")
            print(f"   Verdict: {result['verdict']}")
            print(f"   Confidence: {result['confidence']:.2%}")
            print(f"   Evidence: {len(result['evidence'])} items")

        # Search evidence
        print("\n3. Searching evidence...")
        search_results = client.search_evidence("climate change", limit=5)

        if search_results:
            print(f"   Found: {search_results['count']} results")
            print(f"   Query time: {search_results['query_time_ms']:.2f}ms")

        # Generate embeddings
        print("\n4. Generating embeddings...")
        texts = ["Hello world", "TruthGraph is awesome"]
        embed_results = client.generate_embeddings(texts)

        if embed_results:
            print(f"   Generated: {embed_results['count']} embeddings")
            print(f"   Dimension: {embed_results['dimension']}")

        # NLI inference
        print("\n5. Running NLI inference...")
        nli_result = client.nli_inference(
            "The Earth revolves around the Sun",
            "The Earth orbits the Sun"
        )

        if nli_result:
            print(f"   Label: {nli_result['label']}")
            print(f"   Confidence: {nli_result['confidence']:.2%}")

        # Rate limit stats
        print("\n6. Getting rate limit stats...")
        stats = client.get_rate_limit_stats()

        if stats and 'rate_limit_statistics' in stats:
            rl_stats = stats['rate_limit_statistics']
            print(f"   Total requests: {rl_stats.get('total_requests', 0)}")
            print(f"   Total violations: {rl_stats.get('total_violations', 0)}")

    print("\n" + "=" * 80)
    print("Integration example completed!")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
