from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "TheJust Note API"
    api_prefix: str = "/api/v1"
    database_url: str = "postgresql+psycopg://sermonnote:sermonnote@localhost:5432/sermonnote"
    redis_url: str = "redis://localhost:6379/0"
    jwt_secret: str = "development-only-change-me"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 20
    refresh_token_days: int = 14
    openai_api_key: str | None = None
    openai_model: str = "gpt-4.1-mini"
    transcription_model: str = "whisper-1"
    frontend_origin: str = "http://localhost:3000"
    upload_dir: str = "/var/lib/thejustnote/uploads"
    max_upload_bytes: int = 524288000
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
