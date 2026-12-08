from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    app_env: str = "development"
    app_secret: str = "change-me"
    bot_token: str = ""
    bot_username: str = ""
    webapp_url: str = ""
    database_url: str = "postgresql+psycopg://gather:gather_dev_password@localhost:5432/gather"
    redis_url: str = "redis://localhost:6379/0"
    telegram_init_data_max_age_seconds: int = 86400
    allow_dev_auth: bool = False
    dev_telegram_user_id: int = 100000001
    gather_group_chat_id: int | None = None
    default_city: str = "Gomel"
    default_country: str = "Belarus"
    cors_origins: str = "http://localhost:5173"

settings = Settings()
