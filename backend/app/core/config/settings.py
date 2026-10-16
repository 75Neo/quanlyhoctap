from pydantic import PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppConfig(BaseSettings):
    database_url: PostgresDsn = PostgresDsn("postgres://foo:bar@localhost:5432/dbName")
    uvicorn_port: int = 8080

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


app_config = AppConfig()
