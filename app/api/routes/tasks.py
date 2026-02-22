from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.api.deps import get_db, get_current_user
from app.schemas.task import TaskCreate, TaskUpdate, TaskOut, TaskQuery
from app.crud import task as crud
from app.models.user import User

router = APIRouter()


@router.post("/", response_model=TaskOut)
def create_task(
    task_in: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return crud.create_task(db, task_in, current_user.id)


@router.get("/", response_model=dict)
def list_tasks(
    search: str = Query(None, description="Search in title and description"),
    priority: str = Query(None, description="Filter by priority (low, medium, high)"),
    status: str = Query(None, description="Filter by status (todo, in_progress, done)"),
    completed: bool = Query(None, description="Filter by completion status"),
    due_before: str = Query(None, description="Tasks due before this date (ISO format)"),
    due_after: str = Query(None, description="Tasks due after this date (ISO format)"),
    sort_by: str = Query("created_at", description="Sort field (created_at, updated_at, due_date, title, priority)"),
    sort_order: str = Query("desc", description="Sort order (asc, desc)"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get tasks with advanced filtering, sorting, and pagination."""
    
    # Build query parameters
    query_params = TaskQuery(
        search=search,
        priority=priority,
        status=status,
        completed=completed,
        due_before=due_before,
        due_after=due_after,
        sort_by=sort_by,
        sort_order=sort_order,
        page=page,
        page_size=page_size
    )
    
    tasks, total = crud.get_tasks(db, current_user.id, query_params)
    
    # Convert SQLAlchemy objects to Pydantic models
    task_outs = [TaskOut.model_validate(task) for task in tasks]
    
    # Calculate pagination info
    total_pages = (total + page_size - 1) // page_size
    has_next = page < total_pages
    has_prev = page > 1
    
    return {
        "items": task_outs,
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": total_pages,
            "has_next": has_next,
            "has_prev": has_prev
        }
    }


@router.get("/statistics", response_model=dict)
def get_task_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get task statistics for the current user."""
    return crud.get_task_statistics(db, current_user.id)


@router.get("/{task_id}", response_model=TaskOut)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = crud.get_task(db, task_id, current_user.id)

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return task


@router.put("/{task_id}", response_model=TaskOut)
def update_task_put(
    task_id: int,
    task_in: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a task with PUT (full update)."""
    task = crud.update_task(db, task_id, task_in, current_user.id)
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return task


@router.patch("/{task_id}", response_model=TaskOut)
def update_task_patch(
    task_id: int,
    task_in: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a task with PATCH (partial update)."""
    task = crud.update_task(db, task_id, task_in, current_user.id)
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return task


@router.delete("/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    success = crud.delete_task(db, task_id, current_user.id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return {"ok": True}
