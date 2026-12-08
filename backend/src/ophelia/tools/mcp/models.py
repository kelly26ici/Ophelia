from pydantic import BaseModel, Field, HttpUrl


class McpEndpoint(BaseModel):
    name: str = Field(min_length=1)
    url: HttpUrl
    headers: dict[str, str] = Field(default_factory=dict)
