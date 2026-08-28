from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.api.v1 import api_v1_router
from sentence_transformers import SentenceTransformer

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load PyTorch weights once into RAM
    app.state.embedding_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    yield
    # Shutdown: Clean up resources
    app.state.embedding_model = None

app = FastAPI(
    title="AI Backend API",
    version="0.1.0",
    lifespan=lifespan
)

app.include_router(api_v1_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "AI Backend Service Running"}