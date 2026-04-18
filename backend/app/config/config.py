from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, computed_field, field_validator
from functools import lru_cache
from typing import List, Union
import os


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",
        json_schema_extra={
            "origins": {"format": "string", "description": "Comma-separated origins"}
        }
    )
    
    # Database
    database_url: str = Field(default="postgresql://postgres:password@localhost:5432/project_flow_db")
    sqlalchemy_echo: bool = Field(default=False)

    # JWT
    secret_key: str = Field(default="your-secret-key-change-in-production-min-32-chars")
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Server
    api_version: str = "v1"
    debug: bool = Field(default=False)
    environment: str = "development"

    # Groq AI
    groq_api_key: str = Field(default="")
    groq_model: str = "llama-3.1-70b-versatile"

    # CORS - Store as comma-separated string
    origins: str = Field(
        default="http://localhost:8080,http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173"
    )

    # WebSocket
    ws_workers: int = 4

    # File Storage
    file_upload_dir: str = "./uploads"
    max_file_size: int = 10485760  # 10MB

    # Logging
    log_level: str = "INFO"

    @field_validator("origins", mode="before")
    @classmethod
    def parse_origins(cls, v: Union[str, list]) -> str:
        """Ensure origins is always a string, even if passed as list"""
        if isinstance(v, list):
            return ",".join(v)
        return v or "http://localhost:5173"

    @computed_field
    @property
    def origins_list(self) -> List[str]:
        """Parse origins string into list"""
        if isinstance(self.origins, list):
            return self.origins
        if isinstance(self.origins, str) and self.origins:
            origins_list = [origin.strip() for origin in self.origins.split(",") if origin.strip()]
            return origins_list if origins_list else ["http://localhost:5173"]
        return ["http://localhost:5173"]


@lru_cache()
def get_settings():
    return Settings()
