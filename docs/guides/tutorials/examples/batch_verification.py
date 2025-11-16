"""Batch Claim Verification Example.

This example demonstrates efficient batch processing of multiple claims
with proper rate limiting, concurrency control, and progress tracking.

Requirements:
    pip install httpx tqdm

Usage:
    python batch_verification.py

Author: TruthGraph Team
License: MIT
"""

import asyncio
import time
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import httpx
from tqdm import tqdm


# Configuration
BASE_URL = "http://localhost:8000"
TIMEOUT = 30.0
RATE_LIMIT = 5  # requests per minute
RATE_WINDOW = 60  # seconds


@dataclass
class VerificationResult:
    """Container for verification result with metadata."""
    claim: str
    verdict: Optional[str]
    confidence: Optional[float]
    evidence_count: int
    processing_time_ms: float
    timestamp: datetime
    error: Optional[str] = None

    @property
    def success(self) -> bool:
        """Check if verification was successful."""
        return self.verdict is not None

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            'claim': self.claim,
            'verdict': self.verdict,
            'confidence': self.confidence,
            'evidence_count': self.evidence_count,
            'processing_time_ms': self.processing_time_ms,
            'timestamp': self.timestamp.isoformat(),
            'error': self.error,
            'success': self.success
        }


class BatchVerifier:
    """Batch claim verifier with rate limiting and progress tracking."""

    def __init__(
        self,
        base_url: str = BASE_URL,
        rate_limit: int = RATE_LIMIT,
        rate_window: int = RATE_WINDOW
    ):
        """
        Initialize batch verifier.

        Args:
            base_url: TruthGraph API base URL
            rate_limit: Maximum requests per rate window
            rate_window: Time window in seconds
        """
        self.base_url = base_url
        self.rate_limit = rate_limit
        self.rate_window = rate_window
        self.results: List[VerificationResult] = []

    def verify_sequential(
        self,
        claims: List[str],
        show_progress: bool = True
    ) -> List[VerificationResult]:
        """
        Verify claims sequentially with rate limiting.

        Args:
            claims: List of claims to verify
            show_progress: Show progress bar

        Returns:
            List of VerificationResult objects
        """
        results = []
        delay = self.rate_window / self.rate_limit  # Delay between requests

        # Create progress bar
        iterator = tqdm(claims, desc="Verifying claims") if show_progress else claims

        for i, claim in enumerate(iterator):
            # Verify claim
            result = self._verify_single(claim)
            results.append(result)

            # Rate limit delay (except for last request)
            if i < len(claims) - 1:
                time.sleep(delay)

        self.results = results
        return results

    async def verify_concurrent(
        self,
        claims: List[str],
        max_concurrent: int = 3,
        show_progress: bool = True
    ) -> List[VerificationResult]:
        """
        Verify claims concurrently with controlled concurrency.

        Args:
            claims: List of claims to verify
            max_concurrent: Maximum concurrent requests
            show_progress: Show progress bar

        Returns:
            List of VerificationResult objects
        """
        results = []
        semaphore = asyncio.Semaphore(max_concurrent)

        # Create progress bar
        pbar = tqdm(total=len(claims), desc="Verifying claims") if show_progress else None

        async def verify_with_semaphore(claim: str) -> VerificationResult:
            """Verify claim with semaphore."""
            async with semaphore:
                result = await self._verify_single_async(claim)
                if pbar:
                    pbar.update(1)
                return result

        # Create tasks
        tasks = [verify_with_semaphore(claim) for claim in claims]

        # Execute with rate limiting
        batch_size = max_concurrent
        for i in range(0, len(tasks), batch_size):
            batch = tasks[i:i + batch_size]
            batch_results = await asyncio.gather(*batch)
            results.extend(batch_results)

            # Delay between batches (except last)
            if i + batch_size < len(tasks):
                await asyncio.sleep(self.rate_window)

        if pbar:
            pbar.close()

        self.results = results
        return results

    def _verify_single(self, claim: str) -> VerificationResult:
        """
        Verify a single claim (synchronous).

        Args:
            claim: Claim text to verify

        Returns:
            VerificationResult object
        """
        start_time = time.time()

        try:
            with httpx.Client(timeout=TIMEOUT) as client:
                response = client.post(
                    f"{self.base_url}/api/v1/verify",
                    json={"claim": claim}
                )

                processing_time = (time.time() - start_time) * 1000

                if response.status_code == 200:
                    data = response.json()
                    return VerificationResult(
                        claim=claim,
                        verdict=data['verdict'],
                        confidence=data['confidence'],
                        evidence_count=len(data.get('evidence', [])),
                        processing_time_ms=processing_time,
                        timestamp=datetime.now()
                    )
                else:
                    return VerificationResult(
                        claim=claim,
                        verdict=None,
                        confidence=None,
                        evidence_count=0,
                        processing_time_ms=processing_time,
                        timestamp=datetime.now(),
                        error=f"HTTP {response.status_code}"
                    )

        except Exception as e:
            processing_time = (time.time() - start_time) * 1000
            return VerificationResult(
                claim=claim,
                verdict=None,
                confidence=None,
                evidence_count=0,
                processing_time_ms=processing_time,
                timestamp=datetime.now(),
                error=str(e)
            )

    async def _verify_single_async(self, claim: str) -> VerificationResult:
        """
        Verify a single claim (asynchronous).

        Args:
            claim: Claim text to verify

        Returns:
            VerificationResult object
        """
        start_time = time.time()

        try:
            async with httpx.AsyncClient(timeout=TIMEOUT) as client:
                response = await client.post(
                    f"{self.base_url}/api/v1/verify",
                    json={"claim": claim}
                )

                processing_time = (time.time() - start_time) * 1000

                if response.status_code == 200:
                    data = response.json()
                    return VerificationResult(
                        claim=claim,
                        verdict=data['verdict'],
                        confidence=data['confidence'],
                        evidence_count=len(data.get('evidence', [])),
                        processing_time_ms=processing_time,
                        timestamp=datetime.now()
                    )
                else:
                    return VerificationResult(
                        claim=claim,
                        verdict=None,
                        confidence=None,
                        evidence_count=0,
                        processing_time_ms=processing_time,
                        timestamp=datetime.now(),
                        error=f"HTTP {response.status_code}"
                    )

        except Exception as e:
            processing_time = (time.time() - start_time) * 1000
            return VerificationResult(
                claim=claim,
                verdict=None,
                confidence=None,
                evidence_count=0,
                processing_time_ms=processing_time,
                timestamp=datetime.now(),
                error=str(e)
            )

    def print_summary(self):
        """Print summary of batch verification results."""
        if not self.results:
            print("No results to summarize")
            return

        print("\n" + "=" * 80)
        print("BATCH VERIFICATION SUMMARY")
        print("=" * 80)

        # Overall statistics
        total = len(self.results)
        successful = sum(1 for r in self.results if r.success)
        failed = total - successful

        print(f"\nTotal Claims: {total}")
        print(f"Successful: {successful} ({successful/total*100:.1f}%)")
        print(f"Failed: {failed} ({failed/total*100:.1f}%)")

        # Verdict distribution
        if successful > 0:
            supported = sum(1 for r in self.results if r.verdict == 'SUPPORTED')
            refuted = sum(1 for r in self.results if r.verdict == 'REFUTED')
            insufficient = sum(1 for r in self.results if r.verdict == 'INSUFFICIENT')

            print(f"\nVerdict Distribution:")
            print(f"  SUPPORTED: {supported} ({supported/successful*100:.1f}%)")
            print(f"  REFUTED: {refuted} ({refuted/successful*100:.1f}%)")
            print(f"  INSUFFICIENT: {insufficient} ({insufficient/successful*100:.1f}%)")

        # Performance statistics
        processing_times = [r.processing_time_ms for r in self.results if r.success]
        if processing_times:
            avg_time = sum(processing_times) / len(processing_times)
            max_time = max(processing_times)
            min_time = min(processing_times)

            print(f"\nPerformance:")
            print(f"  Average Time: {avg_time:.2f}ms")
            print(f"  Max Time: {max_time:.2f}ms")
            print(f"  Min Time: {min_time:.2f}ms")

        # Confidence statistics
        confidences = [r.confidence for r in self.results if r.confidence is not None]
        if confidences:
            avg_conf = sum(confidences) / len(confidences)
            print(f"\n  Average Confidence: {avg_conf:.2%}")

        print("\n" + "=" * 80)


def main():
    """Run batch verification examples."""
    print("\n" + "=" * 80)
    print("TruthGraph - Batch Verification Example")
    print("=" * 80)

    # Sample claims
    claims = [
        "The Earth is approximately 4.54 billion years old",
        "Water boils at 100°C at sea level",
        "The speed of light is about 300,000 km/s",
        "Humans have 23 pairs of chromosomes",
        "The Great Wall of China is visible from space",
        "Mount Everest is the tallest mountain on Earth",
        "Goldfish have a 3-second memory",
        "Lightning never strikes the same place twice",
        "We use only 10% of our brains",
        "Bats are blind"
    ]

    print(f"\nProcessing {len(claims)} claims...\n")

    # Method 1: Sequential verification
    print("Method 1: Sequential Verification")
    print("-" * 80)
    verifier = BatchVerifier()
    results_seq = verifier.verify_sequential(claims, show_progress=True)
    verifier.print_summary()

    # Method 2: Concurrent verification (commented out for sequential example)
    # Uncomment to test concurrent mode
    """
    print("\n\nMethod 2: Concurrent Verification")
    print("-" * 80)
    verifier_concurrent = BatchVerifier()
    results_concurrent = asyncio.run(
        verifier_concurrent.verify_concurrent(claims, max_concurrent=3, show_progress=True)
    )
    verifier_concurrent.print_summary()
    """

    print("\n" + "=" * 80)
    print("Batch verification completed!")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
