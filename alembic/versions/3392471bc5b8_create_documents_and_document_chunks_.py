"""create documents and document_chunks tables

Revision ID: 3392471bc5b8
Revises: 996fe6203289
Create Date: 2026-08-18 20:09:20.163197

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import pgvector.sqlalchemy


# revision identifiers, used by Alembic.
revision: str = '3392471bc5b8'
down_revision: Union[str, Sequence[str], None] = '996fe6203289'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # 1. Enable pgvector extension before creating tables using vector types
    op.execute(sa.text("CREATE EXTENSION IF NOT EXISTS vector;"))

    # 2. Table definitions
    op.create_table('documents',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('filename', sa.String(length=255), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_documents_id'), 'documents', ['id'], unique=False)

    op.create_table('document_chunks',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('document_id', sa.Integer(), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('embedding', pgvector.sqlalchemy.Vector(384), nullable=False),
        sa.ForeignKeyConstraint(['document_id'], ['documents.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_document_chunks_id'), 'document_chunks', ['id'], unique=False)

    # 3. Full-text search column
    op.execute(sa.text("""
        ALTER TABLE document_chunks 
        ADD COLUMN IF NOT EXISTS content_tsvector tsvector 
        GENERATED ALWAYS AS (to_tsvector('english', content)) STORED;
    """))

    # 4. HNSW Vector and GIN Full-Text Indexes
    op.execute(sa.text("""
        CREATE INDEX IF NOT EXISTS idx_chunks_embedding 
        ON document_chunks USING hnsw (embedding vector_cosine_ops);
    """))
    op.execute(sa.text("""
        CREATE INDEX IF NOT EXISTS idx_chunks_tsvector 
        ON document_chunks USING gin (content_tsvector);
    """))


def downgrade() -> None:
    """Downgrade schema."""
    op.execute(sa.text("DROP INDEX IF EXISTS idx_chunks_tsvector;"))
    op.execute(sa.text("DROP INDEX IF EXISTS idx_chunks_embedding;"))
    op.drop_index(op.f('ix_document_chunks_id'), table_name='document_chunks')
    op.drop_table('document_chunks')
    op.drop_index(op.f('ix_documents_id'), table_name='documents')
    op.drop_table('documents')