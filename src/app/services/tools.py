from sqlalchemy import func, select
from app.db.session import AsyncSessionLocal
from app.models.user import User  # Import your SQLAlchemy User model

async def get_database_user_count() -> str:
    """Retrieves the total count of registered users"""
    async with AsyncSessionLocal() as session:
        try:
            stmt = select(func.count(User.id))
            result = await session.execute(stmt)
            total_users = result.scalar()
            return f"Total registered users in database: {total_users}"
        except Exception as e:
            return f"Database query failed: {str(e)}"

def get_weather_forecast(location: str) -> str:
    """Fetches the live weather forecast for a given city or location."""
    # In production, replace this with an actual API call (e.g., OpenWeatherMap)
    return f"The current weather in {location} is 28°C and sunny with light winds."

# Registry mapping tool names to python callables
TOOL_REGISTRY = {
    "get_database_user_count": get_database_user_count,
    "get_weather_forecast": get_weather_forecast,
}