import pytest
from fastapi.testclient import TestClient
from datetime import datetime, timedelta
from app.models.task import Priority, Status


class TestEnhancedTasks:
    """Test enhanced task features."""

    def test_create_task_with_priority_and_status(self, client: TestClient, auth_headers):
        """Test creating a task with priority and status."""
        task_data = {
            "title": "High Priority Task",
            "description": "Important task",
            "priority": "high",
            "status": "todo",
            "due_date": (datetime.now() + timedelta(days=7)).isoformat()
        }
        
        response = client.post("/tasks/", json=task_data, headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["priority"] == "high"
        assert data["status"] == "todo"
        assert data["due_date"] is not None
        assert "created_at" in data
        assert "updated_at" in data

    def test_filter_tasks_by_priority(self, client: TestClient, auth_headers):
        """Test filtering tasks by priority."""
        # Create tasks with different priorities
        client.post("/tasks/", json={"title": "Low Priority", "priority": "low"}, headers=auth_headers)
        client.post("/tasks/", json={"title": "High Priority", "priority": "high"}, headers=auth_headers)
        client.post("/tasks/", json={"title": "Medium Priority", "priority": "medium"}, headers=auth_headers)
        
        # Filter by high priority
        response = client.get("/tasks/?priority=high", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        tasks = data["items"]
        assert len(tasks) == 1
        assert tasks[0]["priority"] == "high"

    def test_filter_tasks_by_status(self, client: TestClient, auth_headers):
        """Test filtering tasks by status."""
        # Create tasks with different statuses
        client.post("/tasks/", json={"title": "Todo Task", "status": "todo"}, headers=auth_headers)
        client.post("/tasks/", json={"title": "In Progress Task", "status": "in_progress"}, headers=auth_headers)
        client.post("/tasks/", json={"title": "Done Task", "status": "done"}, headers=auth_headers)
        
        # Filter by in_progress status
        response = client.get("/tasks/?status=in_progress", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        tasks = data["items"]
        assert len(tasks) == 1
        assert tasks[0]["status"] == "in_progress"

    def test_search_tasks(self, client: TestClient, auth_headers):
        """Test searching tasks."""
        # Create tasks
        client.post("/tasks/", json={"title": "Important Meeting", "description": "Team sync"}, headers=auth_headers)
        client.post("/tasks/", json={"title": "Code Review", "description": "Review PR"}, headers=auth_headers)
        client.post("/tasks/", json={"title": "Documentation", "description": "Write docs"}, headers=auth_headers)
        
        # Search for "meeting"
        response = client.get("/tasks/?search=meeting", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        tasks = data["items"]
        assert len(tasks) == 1
        assert "meeting" in tasks[0]["title"].lower()

    def test_sort_tasks(self, client: TestClient, auth_headers):
        """Test sorting tasks."""
        # Create tasks with different titles
        client.post("/tasks/", json={"title": "A Task"}, headers=auth_headers)
        client.post("/tasks/", json={"title": "Z Task"}, headers=auth_headers)
        client.post("/tasks/", json={"title": "M Task"}, headers=auth_headers)
        
        # Sort by title ascending
        response = client.get("/tasks/?sort_by=title&sort_order=asc", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        tasks = data["items"]
        assert len(tasks) == 3
        assert tasks[0]["title"] == "A Task"
        assert tasks[1]["title"] == "M Task"
        assert tasks[2]["title"] == "Z Task"

    def test_pagination(self, client: TestClient, auth_headers):
        """Test task pagination."""
        # Create 5 tasks
        for i in range(5):
            client.post("/tasks/", json={"title": f"Task {i+1}"}, headers=auth_headers)
        
        # Get first page (page_size=2)
        response = client.get("/tasks/?page=1&page_size=2", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        tasks = data["items"]
        pagination = data["pagination"]
        
        assert len(tasks) == 2
        assert pagination["page"] == 1
        assert pagination["page_size"] == 2
        assert pagination["total"] == 5
        assert pagination["total_pages"] == 3
        assert pagination["has_next"] is True
        assert pagination["has_prev"] is False

    def test_task_statistics(self, client: TestClient, auth_headers):
        """Test task statistics endpoint."""
        # Create tasks with different properties
        client.post("/tasks/", json={"title": "Task 1", "priority": "high", "status": "todo"}, headers=auth_headers)
        client.post("/tasks/", json={"title": "Task 2", "priority": "medium", "status": "done"}, headers=auth_headers)
        client.post("/tasks/", json={"title": "Task 3", "priority": "low", "status": "in_progress"}, headers=auth_headers)
        
        # Get statistics
        response = client.get("/tasks/statistics", headers=auth_headers)
        
        assert response.status_code == 200
        stats = response.json()
        
        assert stats["total_tasks"] == 3
        assert stats["completed_tasks"] == 1
        assert stats["completion_rate"] == 33.33
        assert stats["by_priority"]["high"] == 1
        assert stats["by_priority"]["medium"] == 1
        assert stats["by_priority"]["low"] == 1
        assert stats["by_status"]["todo"] == 1
        assert stats["by_status"]["in_progress"] == 1
        assert stats["by_status"]["done"] == 1

    def test_update_task_status(self, client: TestClient, auth_headers):
        """Test updating task status."""
        # Create task
        create_response = client.post("/tasks/", json={"title": "Test Task"}, headers=auth_headers)
        task_id = create_response.json()["id"]
        
        # Update status to in_progress
        response = client.patch(
            f"/tasks/{task_id}",
            json={"status": "in_progress"},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "in_progress"

    def test_due_date_filtering(self, client: TestClient, auth_headers):
        """Test filtering by due date."""
        future_date = (datetime.now() + timedelta(days=10)).isoformat()
        past_date = (datetime.now() - timedelta(days=10)).isoformat()
        
        # Create tasks with different due dates
        client.post("/tasks/", json={"title": "Future Task", "due_date": future_date}, headers=auth_headers)
        client.post("/tasks/", json={"title": "Past Task", "due_date": past_date}, headers=auth_headers)
        
        # Filter for future tasks
        response = client.get(f"/tasks/?due_after={datetime.now().isoformat()}", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        tasks = data["items"]
        assert len(tasks) == 1
        assert tasks[0]["title"] == "Future Task"
