from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from loguru import logger
from sentence_transformers import SentenceTransformer
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_embedding_model
from app.services.ingestion import IngestionService

router = APIRouter()


@router.post("/upload-pdf", status_code=status.HTTP_201_CREATED)
async def upload_pdf(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    model: SentenceTransformer = Depends(get_embedding_model),
):
    """
    Accepts a PDF upload, extracts text, chunks it, generates vector embeddings 
    in safe mini-batches, and persists parent Document and DocumentChunks in PostgreSQL.
    """
    logger.info(f"Received PDF upload request: '{file.filename}'")

    # 1. Validate file extension
    if not file.filename.lower().endswith(".pdf"):
        logger.warning(f"Rejected upload for '{file.filename}': Invalid file format.")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file format. Only PDF files (.pdf) are supported.",
        )

    # 2. Read raw binary bytes into memory
    pdf_bytes = await file.read()
    if not pdf_bytes:
        logger.warning(f"Rejected upload for '{file.filename}': Empty file.")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    logger.info(f"Processing PDF '{file.filename}' ({len(pdf_bytes)} bytes)...")

    # 3. Process document through IngestionService pipeline
    try:
        chunks_count = await IngestionService.ingest_pdf(
            db=db,
            filename=file.filename,
            pdf_bytes=pdf_bytes,
            model=model,  # Passed lifespan model instance down to ingestion service
        )
        
        logger.success(
            f"Successfully ingested '{file.filename}' -> {chunks_count} chunks created."
        )
        return {
            "message": "File successfully processed and ingested into vector database.",
            "filename": file.filename,
            "chunks_created": chunks_count,
        }
    except ValueError as e:
        await db.rollback()
        logger.error(f"Validation error during ingestion for '{file.filename}': {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        await db.rollback()
        logger.exception(
            f"Unexpected server failure during PDF ingestion for '{file.filename}'"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred during ingestion: {str(e)}",
        )