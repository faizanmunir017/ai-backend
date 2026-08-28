import asyncio
from typing import List
from loguru import logger
from sentence_transformers import SentenceTransformer
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document, DocumentChunk
from app.services.embedding import embedding_service
from app.utils.pdf_processor import PDFProcessor 


class IngestionService:
    SAFE_BATCH_SIZE: int = 64

    @classmethod
    async def ingest_pdf(
        cls,
        db: AsyncSession,
        filename: str,
        pdf_bytes: bytes,
        model: SentenceTransformer,
        chunk_size: int = 500,
        chunk_overlap: int = 100,
    ) -> int:
        # Step 1: Extract text
        logger.info(f"Extracting text from PDF '{filename}'...")
        raw_text = PDFProcessor.extract_text(pdf_bytes)
        if not raw_text.strip():
            logger.warning(f"Failed ingestion for '{filename}': PDF contains no text.")
            raise ValueError("No extractable text found in PDF.")

        # Step 2: Chunk text
        chunks: List[str] = PDFProcessor.chunk_text(
            raw_text, chunk_size=chunk_size, chunk_overlap=chunk_overlap
        )
        total_chunks = len(chunks)
        logger.info(f"Split '{filename}' into {total_chunks} chunks.")

        # Step 3: Create parent Document record
        doc = Document(filename=filename)
        db.add(doc)
        await db.flush()

        # Step 4: Batch embedding generation and DB staging
        logger.info(f"Generating embeddings for {total_chunks} chunks in batches of {cls.SAFE_BATCH_SIZE}...")
        
        for i in range(0, total_chunks, cls.SAFE_BATCH_SIZE):
            batch_chunks = chunks[i : i + cls.SAFE_BATCH_SIZE]

            # 2. Offloaded CPU/GPU computation to thread pool and passed model instance
            batch_embeddings = await asyncio.to_thread(
                embedding_service.generate_embeddings,
                model,
                batch_chunks,
                cls.SAFE_BATCH_SIZE,
            )

            db_chunks = [
                DocumentChunk(
                    document_id=doc.id,
                    content=chunk_text,
                    embedding=emb,
                )
                for chunk_text, emb in zip(batch_chunks, batch_embeddings)
            ]

            db.add_all(db_chunks)
            await db.flush()
            logger.debug(f"Staged chunks {i + 1} to {min(i + cls.SAFE_BATCH_SIZE, total_chunks)} of {total_chunks}")

        # Step 5: Final commit
        await db.commit()
        logger.success(f"Persisted document '{filename}' (ID: {doc.id}) with {total_chunks} chunks.")

        return total_chunks