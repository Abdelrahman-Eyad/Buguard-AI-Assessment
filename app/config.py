from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = Field("sqlite:///./buguard.db", env="DATABASE_URL")
    api_prefix: str = Field("/api", env="API_PREFIX")
    app_name: str = Field("Buguard AI Asset Manager", env="APP_NAME")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
