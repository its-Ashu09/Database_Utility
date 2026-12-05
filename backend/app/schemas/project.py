from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ProjectCreate(BaseModel):
    """Schema for validating a new project creation request."""

    name: str = Field(..., min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    target_db: Literal["postgresql", "mysql"] = "postgresql"


class ProjectResponse(BaseModel):
    """Schema for returning project data in API responses."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    description: str | None
    target_db: str
    owner_id: str
    created_at: datetime
