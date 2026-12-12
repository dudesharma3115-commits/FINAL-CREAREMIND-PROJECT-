from pydantic import BaseModel, Field, ConfigDict
from typing import Any

class TemplateCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    subject: str = Field(min_length=1, max_length=200)
    html_content: str = Field(min_length=1, max_length=100000)

class TemplateUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    subject: str | None = Field(default=None, min_length=1, max_length=200)
    html_content: str | None = Field(default=None, min_length=1, max_length=100000)

class TemplateOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    subject: str
    html_content: str
    created_at: str
    updated_at: str

class RenderRequest(BaseModel):
    variables: dict[str, Any] = Field(default_factory=dict)

class RenderResponse(BaseModel):
    template_id: int
    subject: str
    html: str
    preview_only: bool = True
