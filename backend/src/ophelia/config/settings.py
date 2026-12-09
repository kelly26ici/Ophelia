from pydantic import BaseModel, Field, HttpUrl, PostgresDsn, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from ophelia.config.constants import (
    APP_NAME,
    ASSISTANT_ID,
    COMPOSIO_TOOLKITS,
    DEFAULT_EMBEDDING_DIMS,
    DEFAULT_EMBEDDING_MODEL,
    DEFAULT_JWT_ALGORITHMS,
    DEFAULT_LANGSMITH_ENDPOINT,
    DEFAULT_LANGSMITH_PROJECT,
    DEFAULT_MODEL,
    MAPS_MCP_URL,
    MEMORY_NAMESPACE_PREFIX,
)


class AuthSettings(BaseModel):
    jwks_url: HttpUrl
    issuer: str | None = None
    audience: str | None = None
    algorithms: list[str] = Field(default_factory=lambda: list(DEFAULT_JWT_ALGORITHMS))


class NvidiaSettings(BaseModel):
    api_key: SecretStr
    chat_model: str = DEFAULT_MODEL
    base_url: HttpUrl | None = None
    temperature: float = Field(default=0.2, ge=0.0, le=2.0)


class LangSmithSettings(BaseModel):
    tracing: bool = True
    api_key: SecretStr | None = None
    endpoint: HttpUrl = HttpUrl(DEFAULT_LANGSMITH_ENDPOINT)
    project: str = DEFAULT_LANGSMITH_PROJECT
    workspace_id: str | None = None
    agent_id: str | None = None
    agent_environment: str | None = None


class MemorySettings(BaseModel):
    embedding_model: str = DEFAULT_EMBEDDING_MODEL
    embedding_dims: int = Field(default=DEFAULT_EMBEDDING_DIMS, ge=1, le=2048)
    namespace_prefix: str = MEMORY_NAMESPACE_PREFIX


class DatabaseSettings(BaseModel):
    url: PostgresDsn
    pool_min_size: int = Field(default=1, ge=1)
    pool_max_size: int = Field(default=10, ge=1)


class ServerSettings(BaseModel):
    host: str = "0.0.0.0"
    port: int = Field(default=8000, ge=1, le=65535)
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])


class ComposioSettings(BaseModel):
    api_key: SecretStr
    toolkits: list[str] = Field(default_factory=lambda: list(COMPOSIO_TOOLKITS))
    manage_connections: bool = True
    callback_url: HttpUrl | None = None

    @field_validator("toolkits")
    @classmethod
    def validate_toolkits(cls, value: list[str]) -> list[str]:
        if not value:
            raise ValueError("At least one Composio toolkit must be enabled")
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
    auth: AuthSettings
    nvidia: NvidiaSettings
    langsmith: LangSmithSettings = Field(default_factory=LangSmithSettings)
    memory: MemorySettings = Field(default_factory=MemorySettings)
    database: DatabaseSettings
    server: ServerSettings = Field(default_factory=ServerSettings)
    composio: ComposioSettings
    maps: MapsSettings


def load_settings() -> Settings:
    return Settings()
