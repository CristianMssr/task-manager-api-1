from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc, asc
from app.models.task import Task, Priority, Status
from app.schemas.task import TaskCreate, TaskUpdate, TaskQuery
from typing import List, Optional


def create_task(db: Session, task_in: TaskCreate, owner_id: int):
    # Auto-set completed based on status
    completed = task_in.status == Status.DONE
    
    task = Task(
        title=task_in.title,
        description=task_in.description,
        priority=task_in.priority,
        status=task_in.status,
        due_date=task_in.due_date,
        completed=completed,
        owner_id=owner_id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def get_tasks(
    db: Session, 
    owner_id: int, 
    query_params: TaskQuery = None
) -> tuple[List[Task], int]:
    """Get tasks with filtering, sorting, and pagination."""
    query = db.query(Task).filter(Task.owner_id == owner_id)
    
    if query_params:
        # Apply filters
        if query_params.search:
            search_term = f"%{query_params.search}%"
            query = query.filter(
                or_(
                    Task.title.ilike(search_term),
                    Task.description.ilike(search_term)
                )
            )
        
        if query_params.priority:
            query = query.filter(Task.priority == query_params.priority)
        
        if query_params.status:
            query = query.filter(Task.status == query_params.status)
        
        if query_params.completed is not None:
            query = query.filter(Task.completed == query_params.completed)
        
        if query_params.due_before:
            query = query.filter(Task.due_date <= query_params.due_before)
        
        if query_params.due_after:
            query = query.filter(Task.due_date >= query_params.due_after)
        
        # Apply sorting
        sort_column = getattr(Task, query_params.sort_by, Task.created_at)
        if query_params.sort_order == "desc":
            query = query.order_by(desc(sort_column))
        else:
            query = query.order_by(asc(sort_column))
    
    # Get total count for pagination
    total = query.count()
    
    # Apply pagination
    if query_params:
        offset = (query_params.page - 1) * query_params.page_size
        query = query.offset(offset).limit(query_params.page_size)
    
    return [task for task in query.all()], total


def get_task(db: Session, task_id: int, owner_id: int):
    return (
        db.query(Task)
        .filter(Task.id == task_id, Task.owner_id == owner_id)
        .first()
    )


def update_task(db: Session, task_id: int, task_in: TaskUpdate, owner_id: int):
    """Update a task with partial data."""
    task = db.query(Task).filter(Task.id == task_id, Task.owner_id == owner_id).first()
    if not task:
        return None
    
    # Update only the fields that are provided (not None)
    update_data = task_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)
    
    # Auto-sync completed status with task status
    if task.status == Status.DONE:
        task.completed = True
    elif task.status in [Status.TODO, Status.IN_PROGRESS]:
        task.completed = False
    
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task_id: int, owner_id: int):
    """Delete a task."""
    task = db.query(Task).filter(Task.id == task_id, Task.owner_id == owner_id).first()
    if not task:
        return False
    
    db.delete(task)
    db.commit()
    return True


def get_task_statistics(db: Session, owner_id: int):
    """Get task statistics for a user."""
    total_tasks = db.query(Task).filter(Task.owner_id == owner_id).count()
    completed_tasks = db.query(Task).filter(
        and_(Task.owner_id == owner_id, Task.completed == True)
    ).count()
    
    # Count by priority
    high_priority = db.query(Task).filter(
        and_(Task.owner_id == owner_id, Task.priority == Priority.HIGH)
    ).count()
    medium_priority = db.query(Task).filter(
        and_(Task.owner_id == owner_id, Task.priority == Priority.MEDIUM)
    ).count()
    low_priority = db.query(Task).filter(
        and_(Task.owner_id == owner_id, Task.priority == Priority.LOW)
    ).count()
    
    # Count by status
    todo_count = db.query(Task).filter(
        and_(Task.owner_id == owner_id, Task.status == Status.TODO)
    ).count()
    in_progress_count = db.query(Task).filter(
        and_(Task.owner_id == owner_id, Task.status == Status.IN_PROGRESS)
    ).count()
    done_count = db.query(Task).filter(
        and_(Task.owner_id == owner_id, Task.status == Status.DONE)
    ).count()
    
    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "completion_rate": round((completed_tasks / total_tasks * 100) if total_tasks > 0 else 0, 2),
        "by_priority": {
            "high": high_priority,
            "medium": medium_priority,
            "low": low_priority
        },
        "by_status": {
            "todo": todo_count,
            "in_progress": in_progress_count,
            "done": done_count
        }
    }
