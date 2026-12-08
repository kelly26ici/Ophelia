from pydantic import BaseModel, EmailStr, Field

from ophelia.config import constants


class AgentContext(BaseModel):
    user_id: str = Field(min_length=1)
    email: EmailStr
    thread_id: str = constants.DEFAULT_THREAD_ID


class AgentInput(BaseModel):
    message: str = Field(min_length=1)
    context: AgentContext
