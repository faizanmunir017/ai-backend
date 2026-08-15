# src/app/services/llm_service.py
from app.core.config import settings
from app.services.llm import client
from app.schemas.ai import FinalAnswer, ToolSelectionResponse
from app.services.tools import TOOL_REGISTRY, get_database_user_count, get_weather_forecast

SYSTEM_PROMPT = (
    "You are an intelligent AI assistant capable of invoking system tools to answer questions. "
    "Analyze the user's prompt carefully and decide if you need to execute a tool."
)
    
async def   process_user_query_with_tools(user_query: str) -> str:
    """
    Function calling orchestration loop:
    1. Send user query to LLM with tool descriptions.
    2. Inspect LLM response to see if a tool execution was requested.
    3. Run the requested Python function locally.
    4. Pass the tool result back to the LLM to formulate the final answer.
    """
    # Step 1: Request tool selection from LLM
    decision: ToolSelectionResponse = client.chat.completions.create(
        model=settings.LLM_MODEL,
        response_model=ToolSelectionResponse,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_query},
        ],
    )

    # Step 2: Handle Tool Execution
    tool_output = None

    if decision.tool_call == "get_database_user_count":
        tool_output = await get_database_user_count()

    elif decision.tool_call == "get_weather_forecast" and decision.weather_location:
        tool_output = get_weather_forecast(decision.weather_location)

    if tool_output is not None:
        final_res: FinalAnswer = client.chat.completions.create(
            model=settings.LLM_MODEL,
            response_model=FinalAnswer,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_query},
                {"role": "assistant", "content": f"Executed tool {decision.tool_call} with output: {tool_output}"},
                {"role": "user", "content": "Format this tool output into a helpful response for the user."},
            ],
        )
        return final_res.response

    # Step 3: No tool required or executed
    return decision.direct_answer or "I could not process your request."