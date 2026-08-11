from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str
    redis_url: str = "redis://redis:6379/0"
    ncbi_email: str = "you@example.com"
    ncbi_api_key: str | None = None
    llm_base_url: str = "https://api.openai.com/v1"
    llm_api_key: str | None = None
    llm_model: str = "gpt-4.1-mini"
    # V2: configurable polling cadence + minimum journal credibility to keep noise down
    poll_interval_minutes: int = 15
    min_credibility_score: float = 35.0
    # V4: outbound notification channels (all optional; feature is inert if unset)
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_use_tls: bool = True
    smtp_user: str | None = None
    smtp_password: str | None = None
    smtp_from: str | None = None
    notify_email_to: str | None = None
    telegram_bot_token: str | None = None
    telegram_chat_id: str | None = None
    # V8: auth
    jwt_secret: str = "change-me-in-.env"
    jwt_expire_days: int = 30
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
