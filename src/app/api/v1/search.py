import asyncio
from typing import Any, Dict, List
from fastapi import APIRouter, Depends, Query
from sentence_transformers import SentenceTransformer
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_embedding_model
from app.services.embedding import embedding_service
from app.services.search import HybridSearchService

router = APIRouter()

@router.get("/hybrid-search", response_model=List[Dict[str, Any]])
async def hybrid_search(
    q: str = Query(..., description="Search query string"),
    top_k: int = Query(10, ge=1, le=50, description="Number of results to return"),
    rrf_k: int = Query(60, ge=1, description="RRF smoothing constant"),
    db: AsyncSession = Depends(get_db),
    model: SentenceTransformer = Depends(get_embedding_model),
):
    """
    Executes hybrid search combining PGVector semantic search 
    and Postgres Full-Text Search via Reciprocal Rank Fusion (RRF).
    """
    query_embedding = await asyncio.to_thread(
        embedding_service.generate_single_embedding,
        model,
        q,
    )

    results = await HybridSearchService.hybrid_retrieval(
        db=db,
        query=q,
        embedding=query_embedding,
        top_k=top_k,
        rrf_k=rrf_k,
    )
    return results