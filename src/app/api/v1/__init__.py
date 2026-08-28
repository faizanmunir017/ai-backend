from fastapi import APIRouter
from app.api.v1.users import router as users_router
from app.api.v1.auth import router as auth_router
from app.api.v1.ai import router as ai_router
from app.api.v1.ingestion import router as ingestion_router
from app.api.v1.search import router as search_router

api_v1_router = APIRouter()

api_v1_router.include_router(users_router)
api_v1_router.include_router(auth_router)
api_v1_router.include_router(ai_router)
api_v1_router.include_router(search_router)
api_v1_router.include_router(ingestion_router)