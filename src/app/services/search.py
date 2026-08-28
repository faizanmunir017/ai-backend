from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

class HybridSearchService:
    @staticmethod
    async def hybrid_retrieval(
        db: AsyncSession,
        query: str,
        embedding: list[float],  # Pass the generated query vector here
        top_k: int = 10,
        rrf_k: int = 60,
    ):
        sql = text("""--sql
            WITH vector_search AS (
                SELECT 
                    id, 
                    content, 
                    (1 - (embedding <=> CAST(:embedding AS vector))) AS vector_score,
                    ROW_NUMBER() OVER (ORDER BY embedding <=> CAST(:embedding AS vector)) AS rank
                FROM document_chunks
                ORDER BY embedding <=> CAST(:embedding AS vector)
                LIMIT :limit
            ),
            text_search AS (
                SELECT 
                    id, 
                    content, 
                    ts_rank(content_tsvector, plainto_tsquery('english', :query)) AS text_score,
                    ROW_NUMBER() OVER (
                        ORDER BY ts_rank(content_tsvector, plainto_tsquery('english', :query)) DESC
                    ) AS rank
                FROM document_chunks
                WHERE content_tsvector @@ plainto_tsquery('english', :query)
                ORDER BY text_score DESC
                LIMIT :limit
            )
            SELECT 
                COALESCE(v.id, t.id) AS id,
                COALESCE(v.content, t.content) AS content,
                (COALESCE(1.0 / (:rrf_k + v.rank), 0.0) + COALESCE(1.0 / (:rrf_k + t.rank), 0.0)) AS rrf_score
            FROM vector_search v
            FULL OUTER JOIN text_search t ON v.id = t.id
            ORDER BY rrf_score DESC
            LIMIT :limit;
        """)

        # Format vector as string representation for pgvector if passing raw list
        embedding_str = str(embedding)

        result = await db.execute(
            sql,
            {
                "embedding": embedding_str,
                "query": query,
                "limit": top_k,
                "rrf_k": rrf_k,
            },
        )
        
        return [dict(row) for row in result.mappings()]