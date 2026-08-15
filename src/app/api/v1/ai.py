# src/app/api/v1/ai.py
from fastapi import APIRouter, HTTPException,status
from pydantic import BaseModel
from app.services.llm import extract_task_from_text
from app.schemas.ai import ExtractedTask,QueryResponse,QueryRequest
from app.services.tool_agent import process_user_query_with_tools


router = APIRouter(prefix="/ai", tags=["AI Engineering"])

class TaskRequest(BaseModel):
    text: str

@router.post("/extract-task", response_model=ExtractedTask)
async def extract_task(request: TaskRequest):
    try:
        return extract_task_from_text(request.text)
    except Exception as e:
        # In a real interview, you'd log this error
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/agent-query", response_model=QueryResponse)
async def agent_query_endpoint(payload: QueryRequest):
    try:
        answer = await process_user_query_with_tools(payload.query)
        return QueryResponse(answer=answer)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Agent orchestration failed: {str(e)}"
        )