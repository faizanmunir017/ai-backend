from pydantic import BaseModel, Field
from typing import Optional

class ExtractedTask(BaseModel):
    task_name: str = Field(description="The main action to be taken")
    priority: int = Field(description="Priority from 1 to 5")
    due_date: str | None = Field(description="Due date if mentioned, else null")

class DatabaseUserCountCall(BaseModel):
    """Call this tool when the user asks for user metrics, user counts, or database statistics."""
    pass

class WeatherForecastCall(BaseModel):
    """Call this tool when the user asks about weather or atmospheric conditions in a specific city."""
    location: str = Field(description="The city or country name, e.g., 'Lahore' or 'London'")

class FinalAnswer(BaseModel):
    """Use this to return a direct textual answer when no tools are required or after tool execution."""
    response: str = Field(description="The response message to show the user.")

class ToolSelectionResponse(BaseModel):
    """The decision made by the model on whether to call a tool or answer directly."""
    tool_call: Optional[str] = Field(
        default=None,
        description="Name of the selected tool: 'get_database_user_count' or 'get_weather_forecast'"
    )
    weather_location: Optional[str] = Field(
        default=None,
        description="Location argument if get_weather_forecast is selected"
    )
    direct_answer: Optional[str] = Field(
        default=None,
        description="Direct answer if no tools are required"
    )

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    answer: str