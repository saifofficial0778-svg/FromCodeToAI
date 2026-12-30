from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Question = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]


class ChatTurn(BaseModel):
    """One completed exchange. The client cannot supply system or tool roles."""

    model_config = ConfigDict(extra="forbid")
    question: Question
    answer: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1200)]


class ChatRequest(BaseModel):
    question: Question
    history: list[ChatTurn] = Field(default_factory=list, max_length=4)
