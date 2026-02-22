from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Optional
from app.models.task import Priority, Status


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    priority: Optional[Priority] = Priority.MEDIUM
    status: Optional[Status] = Status.TODO
    due_date: Optional[datetime] = None


class TaskUpdate(BaseModel):
    """Schema for task updates - all fields optional for partial updates."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    priority: Optional[Priority] = None
    status: Optional[Status] = None
    due_date: Optional[datetime] = None
    completed: Optional[bool] = None


class TaskOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    priority: Priority
    status: Status
    due_date: Optional[datetime]
    completed: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TaskQuery(BaseModel):
    """Schema for task query parameters."""
    search: Optional[str] = None
    priority: Optional[Priority] = None
    status: Optional[Status] = None
    completed: Optional[bool] = None
    due_before: Optional[datetime] = None
    due_after: Optional[datetime] = None
    sort_by: Optional[str] = Field("created_at", pattern="^(created_at|updated_at|due_date|title|priority)$")
    sort_order: Optional[str] = Field("desc", pattern="^(asc|desc)$")
    page: int = Field(1, ge=1)
    page_size: int = Field(10, ge=1, le=100)
