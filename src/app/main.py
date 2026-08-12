from fastapi import FastAPI
from app.api.v1.users import router as users_router

app = FastAPI(title="AI Backend API", version="0.1.0")

# Include API Routers
app.include_router(users_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "AI Backend Service Running"}