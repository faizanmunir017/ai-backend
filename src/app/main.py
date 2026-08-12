from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from core.config import settings


@asynccontextmanager
async def lifespan(app:FastAPI):
    print("Starting Enterprise RAG Engine....")
    yield 
    print("Shutting down Enterprise RAG Engine....")


app=FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    description="FAST API backend for EnterPrise core RAG",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers={"*"},
)

@app.get("/health",tags=["Health Check"])
async def health_check():
    return {"status":"healthy", "service":settings.PROJECT_NAME}
