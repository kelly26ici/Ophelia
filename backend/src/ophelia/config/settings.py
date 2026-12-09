from pydantic import BaseModel, EmailStr, Field, HttpUrl, PostgresDsn, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from ophelia.config.constants import (
    ALL_WORKSPACE_SERVICES,
    APP_NAME,
    ASSISTANT_ID,
    COMPOSIO_WHATSAPP_TOOLKIT,
    DEFAULT_EMBEDDING_DIMS,
    DEFAULT_EMBEDDING_MODEL,
    DEFAULT_MODEL,
    GOOGLE_WORKSPACE_MCP_URLS,
    MAPS_MCP_URL,
    MEMORY_NAMESPACE_PREFIX,
)


class UserProfile(BaseModel):
    user_id: str = Field(min_length=1)
    email: EmailStr
    name: str | None = None


class ModelSettings(BaseModel):
    name: str = DEFAULT_MODEL
    google_api_key: SecretStr | None = None
    openai_api_key: SecretStr | None = None
    anthropic_api_key: SecretStr | None = None


class MemorySettings(BaseModel):
    embedding_model: str = DEFAULT_EMBEDDING_MODEL
    embedding_dims: int = Field(default=DEFAULT_EMBEDDING_DIMS, ge=1)
    namespace_prefix: str = MEMORY_NAMESPACE_PREFIX


class DatabaseSettings(BaseModel):
    url: PostgresDsn
    pool_min_size: int = Field(default=1, ge=1)
    pool_max_size: int = Field(default=10, ge=1)


class ServerSettings(BaseModel):
    host: str = "0.0.0.0"
    port: int = Field(default=8000, ge=1, le=65535)
    cors_origins: list[str] = Field(default_factory=lambda: ["*"])


class ComposioSettings(BaseModel):
    api_key: SecretStr
    whatsapp_toolkit: str = COMPOSIO_WHATSAPP_TOOLKIT
    manage_connections: bool = True


class WorkspaceSettings(BaseModel):
    services: list[str] = Field(default_factory=lambda: list(ALL_WORKSPACE_SERVICES))
    oauth_client_id: str | None = None
    oauth_client_secret: SecretStr | None = None
    access_token: SecretStr | None = None
    self_mode: bool = False

    @field_validator("services")
    @classmethod
    def validate_services(cls, value: list[str]) -> list[str]:
        unknown = [service for service in value if service not in GOOGLE_WORKSPACE_MCP_URLS]
        if unknown:
            raise ValueError(f"Unknown Google Workspace MCP services: {unknown}")
        return value


class MapsSettings(BaseModel):
    url: HttpUrl = HttpUrl(MAPS_MCP_URL)
    api_key: SecretStr


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="OPHELIA_",
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )

    app_name: str = APP_NAME
    assistant_id: str = ASSISTANT_ID
    debug: bool = False
    user: UserProfile
    model: ModelSettings = Field(default_factory=ModelSettings)
    memory: MemorySettings = Field(default_factory=MemorySettings)
    database: DatabaseSettings
    server: ServerSettings = Field(default_factory=ServerSettings)
    composio: ComposioSettings
    workspace: WorkspaceSettings = Field(default_factory=WorkspaceSettings)
    maps: MapsSettings


def load_settings() -> Settings:
    return Settings()
