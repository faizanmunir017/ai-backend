from pydantic_settings import BaseSettings,SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME:str= "EnterPrise RAG core"
    API_V1_STR:str="/api/v1"

    GEMINI_API_KEY: str
    LLM_BASE_URL: str = "https://generativelanguage.googleapis.com/v1beta/openai/"
    LLM_MODEL: str = "gemini-2.5-flash"

    DATABASE_URL:str="your-database-url"

    ALLOWED_HOSTS:list[str]=["*"]
    model_config=SettingsConfigDict(env_file=".env",extras="ignore")

    SECRET_KEY: str

settings=Settings()
