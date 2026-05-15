from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Market Analyst App"
    database_url: str = "sqlite:///./market_analyst.db"
    admin_username: str = "admin"
    admin_password: str = "change-me-before-demo"
    secret_key: str = "change-me-to-a-long-random-string"
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from: str = "Market Analyst <noreply@example.com>"


settings = Settings()
