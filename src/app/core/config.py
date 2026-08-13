from pydantic_settings import BaseSettings,SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME:str= "EnterPrise RAG core"
    API_V1_STR:str="/api/v1"

    OPENAI_API_KEY:str="your-openai-api-key-here"
    DATABASE_URL:str="your-database-url"

    ALLOWED_HOSTS:list[str]=["*"]
    model_config=SettingsConfigDict(env_file=".env",extras="ignore")

    SECRET_KEY: str

settings=Settings()
