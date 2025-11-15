"""Phase 1: Add base verification tables (claims, evidence, verdicts)

Revision ID: phase1_base_tables
Revises:
Create Date: 2025-10-20 00:00:00.000000

This migration creates the foundational tables for the verification system:
1. claims - User-submitted claims for verification
2. evidence - Evidence documents and snippets
3. verdicts - Verification results for claims
4. verdict_evidence - Junction table linking verdicts to evidence

Key features:
- UUID primary keys for all tables
- Comprehensive indexing for query performance
- CASCADE delete for referential integrity
- Timestamp audit trail
- PostgreSQL-specific optimizations
"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "phase1_base_tables"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade database schema - add Phase 1 base tables."""

    # Create function for updating updated_at timestamp
    op.execute("""
        CREATE OR REPLACE FUNCTION update_updated_at_column()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = CURRENT_TIMESTAMP;
            RETURN NEW;
        END;
        $$ language 'plpgsql';
    """)

    # 1. Create claims table
    op.create_table(
        "claims",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("text", sa.Text(), nullable=False, comment="The claim text to verify"),
        sa.Column("source_url", sa.String(), nullable=True, comment="Optional source URL"),
        sa.Column(
            "submitted_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
            comment="When the claim was submitted",
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
        comment="Stores user-submitted claims for verification",
    )

    # Create indexes for claims table
    op.create_index(
        "idx_claims_submitted_at", "claims", [sa.text("submitted_at DESC")], unique=False
    )

    # Create trigger for updated_at on claims
    op.execute("""
        CREATE TRIGGER update_claims_updated_at
        BEFORE UPDATE ON claims
        FOR EACH ROW
        EXECUTE FUNCTION update_updated_at_column()
    """)

    # 2. Create evidence table
    op.create_table(
        "evidence",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("content", sa.Text(), nullable=False, comment="Evidence content/text"),
        sa.Column("source_url", sa.String(), nullable=True, comment="Source URL"),
        sa.Column("source_type", sa.String(50), nullable=True, comment="Type of source"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
        comment="Stores evidence documents and snippets",
    )

    # Create indexes for evidence table
    op.create_index(
        "idx_evidence_created_at", "evidence", [sa.text("created_at DESC")], unique=False
    )
    op.create_index("idx_evidence_source_url", "evidence", ["source_url"], unique=False)

    # 3. Create verdicts table
    op.create_table(
        "verdicts",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "claim_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("claims.id", ondelete="CASCADE"),
            nullable=False,
            comment="Claim being verified",
        ),
        sa.Column(
            "verdict",
            sa.String(20),
            nullable=True,
            comment="Verdict: SUPPORTED, REFUTED, or INSUFFICIENT",
        ),
        sa.Column("confidence", sa.Float(), nullable=True, comment="Confidence score (0-1)"),
        sa.Column("reasoning", sa.Text(), nullable=True, comment="Explanation of verdict"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
        comment="Stores verification results for claims",
    )

    # Create indexes for verdicts table
    op.create_index("idx_verdicts_claim_id", "verdicts", ["claim_id"], unique=False)
    op.create_index(
        "idx_verdicts_created_at", "verdicts", [sa.text("created_at DESC")], unique=False
    )

    # Create trigger for updated_at on verdicts
    op.execute("""
        CREATE TRIGGER update_verdicts_updated_at
        BEFORE UPDATE ON verdicts
        FOR EACH ROW
        EXECUTE FUNCTION update_updated_at_column()
    """)

    # 4. Create verdict_evidence junction table
    op.create_table(
        "verdict_evidence",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "verdict_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("verdicts.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "evidence_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("evidence.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "relationship_type",
            sa.String(20),
            nullable=True,
            comment="Relationship: supports, refutes, neutral",
        ),
        sa.Column("confidence", sa.Float(), nullable=True, comment="Confidence in relationship"),
        comment="Junction table linking verdicts to evidence",
    )

    # Create indexes for verdict_evidence table
    op.create_index(
        "idx_verdict_evidence_verdict_id", "verdict_evidence", ["verdict_id"], unique=False
    )
    op.create_index(
        "idx_verdict_evidence_evidence_id", "verdict_evidence", ["evidence_id"], unique=False
    )


def downgrade() -> None:
    """Downgrade database schema - remove Phase 1 base tables."""

    # Drop tables in reverse order (respecting foreign keys)
    op.drop_table("verdict_evidence")
    op.drop_table("verdicts")
    op.drop_table("evidence")
    op.drop_table("claims")

    # Drop the update function
    op.execute("DROP FUNCTION IF EXISTS update_updated_at_column()")
