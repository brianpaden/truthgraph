"""Async Claim Verification Example.

This example demonstrates high-performance async verification using httpx and asyncio
for concurrent claim processing with proper rate limiting and error handling.

Requirements:
    pip install httpx

Usage:
    python async_verification.py

Author: TruthGraph Team
License: MIT
"""

import asyncio
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
from datetime import datetime
import httpx


BASE_URL = "http://localhost:8000"
TIMEOUT = 30.0


@dataclass
class AsyncVerificationResult:
    """Async verification result container."""
    claim: str
    verdict: Optional[str]
    confidence: Optional[float]
    evidence_count: int
    duration_ms: float
    error: Optional[str] = None


class AsyncTruthGraphClient:
    """
    Async TruthGraph client for high-performance verification.

    Example:
        >>> async with AsyncTruthGraphClient() as client:
        ...     result = await client.verify("The Earth is round")
        ...     print(result['verdict'])
    """

    def __init__(self, base_url: str = BASE_URL, timeout: float = TIMEOUT):
        """Initialize async client."""
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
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
        try:
            response = await self.client.post(
                f"{self.base_url}/api/v1/verify",
                json={
                    "claim": claim,
                    "max_evidence": max_evidence,
                    "confidence_threshold": confidence_threshold
                }
            )

            if response.status_code == 200:
                return response.json()
            elif response.status_code == 429:
                retry_after = int(response.headers.get('Retry-After', 60))
                await asyncio.sleep(retry_after)
                return await self.verify(claim, max_evidence, confidence_threshold)
            else:
                return None

        except Exception as e:
            print(f"Error verifying claim: {e}")
            return None

    async def verify_batch(
        self,
        claims: List[str],
        max_concurrent: int = 5
    ) -> List[AsyncVerificationResult]:
        """
        Verify multiple claims concurrently with concurrency control.

        Args:
            claims: List of claims to verify
            max_concurrent: Maximum concurrent requests

        Returns:
            List of AsyncVerificationResult objects
        """
        semaphore = asyncio.Semaphore(max_concurrent)
        tasks = []

        async def verify_with_semaphore(claim: str) -> AsyncVerificationResult:
            async with semaphore:
                start = asyncio.get_event_loop().time()
                result = await self.verify(claim)
                duration = (asyncio.get_event_loop().time() - start) * 1000

                if result:
                    return AsyncVerificationResult(
                        claim=claim,
                        verdict=result['verdict'],
                        confidence=result['confidence'],
                        evidence_count=len(result.get('evidence', [])),
                        duration_ms=duration
                    )
                else:
                    return AsyncVerificationResult(
                        claim=claim,
                        verdict=None,
                        confidence=None,
                        evidence_count=0,
                        duration_ms=duration,
                        error="Verification failed"
                    )

        # Create tasks for all claims
        for claim in claims:
            tasks.append(verify_with_semaphore(claim))

        # Wait for all tasks with progress updates
        print(f"Processing {len(claims)} claims with max {max_concurrent} concurrent requests...")

        results = await asyncio.gather(*tasks)
        return results

    async def get_health(self) -> Optional[Dict[str, Any]]:
        """Get health status."""
        try:
            response = await self.client.get(f"{self.base_url}/health")
            return response.json() if response.status_code == 200 else None
        except:
            return None


async def example_single_verification():
    """Example: Single claim verification."""
    print("\n" + "=" * 80)
    print("Example 1: Single Claim Verification")
    print("=" * 80)

    async with AsyncTruthGraphClient() as client:
        claim = "The Earth orbits around the Sun"
        print(f"\nVerifying: {claim}")

        result = await client.verify(claim)

        if result:
            print(f"Verdict: {result['verdict']}")
            print(f"Confidence: {result['confidence']:.2%}")
            print(f"Evidence: {len(result['evidence'])} items")


async def example_concurrent_verification():
    """Example: Concurrent batch verification."""
    print("\n" + "=" * 80)
    print("Example 2: Concurrent Batch Verification")
    print("=" * 80)

    claims = [
        "The Earth is round",
        "Water boils at 100°C",
        "Python is a programming language",
        "The sky is blue",
        "Cats are mammals"
    ]

    async with AsyncTruthGraphClient() as client:
        print(f"\nVerifying {len(claims)} claims concurrently...")

        results = await client.verify_batch(claims, max_concurrent=3)

        print("\nResults:")
        for result in results:
            if result.verdict:
                print(f"  {result.claim[:50]}: {result.verdict} ({result.confidence:.2%})")
            else:
                print(f"  {result.claim[:50]}: ERROR - {result.error}")


async def example_with_rate_limiting():
    """Example: Batch processing with rate limit awareness."""
    print("\n" + "=" * 80)
    print("Example 3: Batch Processing with Rate Limits")
    print("=" * 80)

    # Many claims to process
    claims = [f"Claim {i}" for i in range(15)]

    async with AsyncTruthGraphClient() as client:
        print(f"\nProcessing {len(claims)} claims in batches...")

        # Process in batches of 3 (under 5/min limit)
        batch_size = 3
        all_results = []

        for i in range(0, len(claims), batch_size):
            batch = claims[i:i + batch_size]
            print(f"\nBatch {i//batch_size + 1}: Processing {len(batch)} claims...")

            results = await client.verify_batch(batch, max_concurrent=batch_size)
            all_results.extend(results)

            # Wait before next batch (except last)
            if i + batch_size < len(claims):
                wait_time = 60  # Wait 60s for rate limit reset
                print(f"Waiting {wait_time}s before next batch...")
                await asyncio.sleep(wait_time)

        print(f"\nCompleted {len(all_results)} verifications")


async def main():
    """Run all async examples."""
    print("\n" + "=" * 80)
    print("TruthGraph - Async Verification Examples")
    print("=" * 80)

    # Check API health
    async with AsyncTruthGraphClient() as client:
        health = await client.get_health()
        if health:
            print(f"\nAPI Status: {health['status']}")
            print(f"Version: {health['version']}")
        else:
            print("\nWarning: Could not connect to API")
            return

    # Run examples
    await example_single_verification()
    await example_concurrent_verification()

    # Uncomment to run rate limit example (takes ~2 minutes)
    # await example_with_rate_limiting()

    print("\n" + "=" * 80)
    print("Async examples completed!")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
