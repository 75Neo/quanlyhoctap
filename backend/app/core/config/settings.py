from pydantic import AnyHttpUrl, Field, PostgresDsn, RedisDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppConfig(BaseSettings):
    database_url: PostgresDsn = PostgresDsn("postgres://foo:bar@localhost:5432/dbName")
    redis_url: RedisDsn = RedisDsn("redis://localhost:6379/0")
    auth_session_ttl_seconds: int = Field(default=86400, ge=60, le=2592000)
    password_recovery_reset_url: AnyHttpUrl = AnyHttpUrl(
        "http://localhost:5173/reset-password"
    )
    auth_cookie_secure: bool = True
    auth_trusted_origins: list[str] = Field(default_factory=list)
    cors_origins: list[str] = Field(default_factory=list)
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


app_config = AppConfig()
