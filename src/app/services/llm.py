import instructor
from openai import OpenAI
from app.core.config import settings
from app.schemas.ai import ExtractedTask

# Initialize client targeting Google's OpenAI-compatible endpoint
client = instructor.from_openai(
    OpenAI(
        api_key=settings.GEMINI_API_KEY,
        base_url=settings.LLM_BASE_URL,
    ),
    mode=instructor.Mode.JSON
)

def extract_task_from_text(text: str) -> ExtractedTask:
    return client.chat.completions.create(
        model=settings.LLM_MODEL,
        response_model=ExtractedTask,
        messages=[
            {
                "role": "system",
                "content": "You are an AI assistant that extracts structured task details.",
            },
            {"role": "user", "content": f"Extract this task: {text}"},
        ],
    )