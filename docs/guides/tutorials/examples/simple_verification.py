"""Simple Claim Verification Example.

This example demonstrates the simplest way to verify claims using the
TruthGraph API with basic error handling and rate limit awareness.

Requirements:
    pip install httpx

Usage:
    python simple_verification.py

Author: TruthGraph Team
License: MIT
"""

import time
from typing import Any, Dict, Optional

import httpx

# Configuration
BASE_URL = "http://localhost:8000"
TIMEOUT = 30.0


def verify_claim(
    claim: str,
    max_evidence: int = 10,
    confidence_threshold: float = 0.7,
    search_mode: str = "hybrid",
) -> Optional[Dict[str, Any]]:
    """
    Verify a single claim using the TruthGraph API.

    Args:
        claim: Claim text to verify
        max_evidence: Maximum evidence items to retrieve (1-50)
        confidence_threshold: Minimum confidence for verdict (0.0-1.0)
        search_mode: Search mode - "hybrid", "vector", or "keyword"

    Returns:
        Verification result dictionary or None on failure

    Example:
        >>> result = verify_claim("The Earth is round")
        >>> print(f"Verdict: {result['verdict']}")
        >>> print(f"Confidence: {result['confidence']:.2%}")
    """
    try:
        # Prepare request
        url = f"{BASE_URL}/api/v1/verify"
        request_data = {
            "claim": claim,
            "max_evidence": max_evidence,
            "confidence_threshold": confidence_threshold,
            "search_mode": search_mode,
        }

        # Make request
        with httpx.Client(timeout=TIMEOUT) as client:
            response = client.post(url, json=request_data)

            # Check for rate limiting
            if response.status_code == 429:
                retry_after = int(response.headers.get("Retry-After", 60))
                print(f"Rate limited. Please wait {retry_after} seconds.")
                return None

            # Check for errors
            if response.status_code != 200:
                print(f"Error: HTTP {response.status_code}")
                print(response.text)
                return None

            # Return result
            return response.json()

    except httpx.TimeoutException:
        print("Request timed out. The claim verification is taking too long.")
        return None

    except httpx.RequestError as e:
        print(f"Request error: {e}")
        return None

    except Exception as e:
        print(f"Unexpected error: {e}")
        return None


def print_result(claim: str, result: Optional[Dict[str, Any]]):
    """
    Print verification result in a readable format.

    Args:
        claim: Original claim text
        result: Verification result dictionary
    """
    print("\n" + "=" * 80)
    print(f"CLAIM: {claim}")
    print("=" * 80)

    if result is None:
        print("Verification failed")
        return

    # Verdict and confidence
    verdict = result["verdict"]
    confidence = result["confidence"]

    # Color-coded verdict display (for terminals supporting ANSI colors)
    verdict_symbols = {"SUPPORTED": "✓", "REFUTED": "✗", "INSUFFICIENT": "?"}

    symbol = verdict_symbols.get(verdict, "?")
    print(f"\n{symbol} VERDICT: {verdict}")
    print(f"  Confidence: {confidence:.2%}")
    print(f"  Processing Time: {result.get('processing_time_ms', 0):.2f}ms")

    # Explanation
    if "explanation" in result:
        print(f"\n  Explanation: {result['explanation']}")

    # Evidence summary
    evidence_count = len(result.get("evidence", []))
    print(f"\n  Evidence Items: {evidence_count}")

    if evidence_count > 0:
        print("\n  Top Evidence:")
        for i, evidence in enumerate(result["evidence"][:3], 1):
            nli_label = evidence.get("nli_label", "unknown")
            nli_conf = evidence.get("nli_confidence", 0)
            similarity = evidence.get("similarity", 0)
            content = evidence.get("content", "")[:100]

            label_symbols = {
                "entailment": "✓ Supports",
                "contradiction": "✗ Refutes",
                "neutral": "~ Neutral",
            }
            label_str = label_symbols.get(nli_label, nli_label)

            print(
                f"\n  {i}. {label_str} (confidence: {nli_conf:.2%}, similarity: {similarity:.2%})"
            )
            print(f"     {content}...")

    print("\n" + "=" * 80)


def main():
    """Run example verifications."""
    print("\n" + "=" * 80)
    print("TruthGraph - Simple Verification Example")
    print("=" * 80)

    # Example claims to verify
    claims = [
        "The Earth orbits around the Sun",
        "Water boils at 100 degrees Celsius at sea level",
        "Python is a programming language created by Guido van Rossum",
        "The Great Wall of China is visible from space with the naked eye",
        "Humans use only 10% of their brain",
    ]

    print(f"\nVerifying {len(claims)} claims...")
    print("This may take a few minutes due to rate limiting.\n")

    # Verify each claim
    for i, claim in enumerate(claims, 1):
        print(f"\n[{i}/{len(claims)}] Verifying: {claim[:60]}...")

        # Verify claim
        result = verify_claim(claim)

        # Print result
        print_result(claim, result)

        # Rate limit safety delay (except for last claim)
        # API limit is 5/min, so wait 12 seconds between requests
        if i < len(claims):
            wait_time = 12
            print(f"\nWaiting {wait_time} seconds before next verification...")
            time.sleep(wait_time)

    print("\n" + "=" * 80)
    print("All verifications completed!")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    # Check if API is available
    try:
        response = httpx.get(f"{BASE_URL}/health", timeout=5.0)
        if response.status_code == 200:
            health = response.json()
            print(f"API Status: {health.get('status', 'unknown')}")
            print(f"API Version: {health.get('version', 'unknown')}\n")
        else:
            print("Warning: API health check failed")
    except Exception as e:
        print(f"Error: Cannot connect to TruthGraph API at {BASE_URL}")
        print(f"Details: {e}")
        print("\nPlease ensure:")
        print("1. TruthGraph is running (task dev)")
        print("2. API is accessible at http://localhost:8000")
        exit(1)

    # Run examples
    main()
