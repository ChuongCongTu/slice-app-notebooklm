from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    gemini_api_key: str
    database_url: str
    skill_script_path: str

    class Config:
        env_file = "d:/notebooklm code/.env"

settings = Settings()
