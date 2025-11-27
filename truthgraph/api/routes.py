"""API routes for TruthGraph v0 claim management.

This module provides REST endpoints for claim CRUD operations:
- POST /claims: Create a new claim for verification
- GET /claims: List all claims with pagination
- GET /claims/{claim_id}: Retrieve a specific claim by ID

All endpoints return claims with their latest verification verdict if available.
"""

import logging
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import ClaimCreate, ClaimListResponse, ClaimResponse
from ..schemas import Claim

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/claims", response_model=ClaimResponse, status_code=201)
def create_claim(claim: ClaimCreate, db: Annotated[Session, Depends(get_db)]):
    """Create a new claim for verification.

    This endpoint creates a claim record in the database. The claim can then be
    submitted for verification via the ML verification pipeline.

    Args:
        claim: ClaimCreate request containing claim text and optional source URL
        db: Database session (injected dependency)

    Returns:
        ClaimResponse with created claim details (no verdict initially)

    Raises:
        HTTPException: 500 if database operation fails

    Example:
        >>> # POST /claims
        >>> {
        ...     "text": "The Earth is round",
        ...     "source_url": "https://example.com/article"
        ... }
        >>> # Response:
        >>> {
        ...     "id": "123e4567-e89b-12d3-a456-426614174000",
        ...     "text": "The Earth is round",
        ...     "source_url": "https://example.com/article",
        ...     "submitted_at": "2025-10-26T12:00:00Z",
        ...     "verdict": null
        ... }
    """
    db_claim = Claim(text=claim.text, source_url=claim.source_url)
    db.add(db_claim)
    db.commit()
    db.refresh(db_claim)

    logger.info(f"Claim created: {db_claim.id}")

    return ClaimResponse(
        id=db_claim.id,
        text=db_claim.text,
        source_url=db_claim.source_url,
        submitted_at=db_claim.submitted_at,
        verdict=None,
    )


@router.get("/claims", response_model=ClaimListResponse)
def list_claims(
    db: Annotated[Session, Depends(get_db)],
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
):
    """List all claims with pagination and their latest verdicts.

    Retrieves claims ordered by submission date (most recent first). Each claim
    includes its latest verification verdict if one exists.

    Args:
        db: Database session (injected dependency)
        skip: Number of records to skip for pagination (default: 0, min: 0)
        limit: Maximum number of records to return (default: 20, min: 1, max: 100)

    Returns:
        ClaimListResponse containing:
            - items: List of claims with verdicts
            - total: Total number of claims in database
            - skip: Current skip offset
            - limit: Current page size

    Raises:
        HTTPException: 500 if database query fails

    Example:
        >>> # GET /claims?skip=0&limit=20
        >>> # Response:
        >>> {
        ...     "items": [
        ...         {
        ...             "id": "123e4567-e89b-12d3-a456-426614174000",
        ...             "text": "The Earth is round",
        ...             "source_url": "https://example.com",
        ...             "submitted_at": "2025-10-26T12:00:00Z",
        ...             "verdict": {
        ...                 "id": "223e4567-e89b-12d3-a456-426614174000",
        ...                 "verdict": "SUPPORTED",
        ...                 "confidence": 0.95,
        ...                 "reasoning": "Strong evidence supports this claim"
        ...             }
        ...         }
        ...     ],
        ...     "total": 150,
        ...     "skip": 0,
        ...     "limit": 20
        ... }
    """
    from ..schemas import VerificationResult

    total = db.query(Claim).count()
    claims = db.query(Claim).order_by(Claim.submitted_at.desc()).offset(skip).limit(limit).all()

    logger.info(f"Claims listed: {len(claims)} of {total}")

    items = []
    for c in claims:
        # Get latest verification result if available
        verification = (
            db.query(VerificationResult)
            .filter(VerificationResult.claim_id == c.id)
            .order_by(VerificationResult.created_at.desc())
            .first()
        )

        items.append(
            ClaimResponse(
                id=c.id,
                text=c.text,
                source_url=c.source_url,
                submitted_at=c.submitted_at,
                verdict={
                    "id": verification.id,
                    "verdict": verification.verdict,
                    "confidence": verification.confidence,
                    "reasoning": verification.reasoning,
                }
                if verification
                else None,
            )
        )

    return ClaimListResponse(
        items=items,
        total=total,
        skip=skip,
        limit=limit,
    )


@router.get("/claims/{claim_id}", response_model=ClaimResponse)
def get_claim(claim_id: UUID, db: Annotated[Session, Depends(get_db)]):
    """Retrieve a specific claim by its UUID.

    Fetches a single claim with its most recent verification verdict if available.

    Args:
        claim_id: UUID of the claim to retrieve
        db: Database session (injected dependency)

    Returns:
        ClaimResponse with claim details and latest verdict (if exists)

    Raises:
        HTTPException: 404 if claim not found, 500 for database errors

    Example:
        >>> # GET /claims/123e4567-e89b-12d3-a456-426614174000
        >>> # Response:
        >>> {
        ...     "id": "123e4567-e89b-12d3-a456-426614174000",
        ...     "text": "The Earth is round",
        ...     "source_url": "https://example.com",
        ...     "submitted_at": "2025-10-26T12:00:00Z",
        ...     "verdict": {
        ...         "id": "223e4567-e89b-12d3-a456-426614174000",
        ...         "verdict": "SUPPORTED",
        ...         "confidence": 0.95,
        ...         "reasoning": "Strong geological and astronomical evidence"
        ...     }
        ... }
    """
    from ..schemas import VerificationResult

    claim = db.query(Claim).filter(Claim.id == claim_id).first()

    if not claim:
        logger.warning(f"Claim not found: {claim_id}")
        raise HTTPException(status_code=404, detail="Claim not found")

    # Get latest verification result if available
    verification = (
        db.query(VerificationResult)
        .filter(VerificationResult.claim_id == claim_id)
        .order_by(VerificationResult.created_at.desc())
        .first()
    )

    logger.info(f"Claim retrieved: {claim_id}")

    return ClaimResponse(
        id=claim.id,
        text=claim.text,
        source_url=claim.source_url,
        submitted_at=claim.submitted_at,
        verdict={
            "id": verification.id,
            "verdict": verification.verdict,
            "confidence": verification.confidence,
            "reasoning": verification.reasoning,
        }
        if verification
        else None,
    )
