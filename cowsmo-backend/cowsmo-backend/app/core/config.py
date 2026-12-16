from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "Cowsmo Space Rescue API"
    app_env: str = "development"
    api_v1_prefix: str = "/api/v1"

    secret_key: str = Field(min_length=32)
    access_token_minutes: int = 20
    refresh_token_days: int = 30

    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_database: str = "cowsmo"

    mysql_host: str = "127.0.0.1"
    mysql_port: int = 3306
    mysql_database: str = "cowsmo_game"
    mysql_user: str = "root"
    mysql_password: str

    mail_host: str | None = None
    mail_port: int = Field(default=587, gt=0, le=65535)
    mail_username: str | None = None
    mail_password: str | None = None
    mail_from: str | None = None
    mail_use_tls: bool = True
    app_public_url: str | None = None
    email_verification_minutes: int = Field(default=30, gt=0, le=1440)
    password_reset_minutes: int = Field(default=30, gt=0, le=1440)

    rate_limit_hmac_key: str | None = None
    rate_limit_policies_json: str | None = None
    trusted_proxy_cidrs: str = ""

    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
