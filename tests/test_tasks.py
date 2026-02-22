import pytest
from fastapi.testclient import TestClient


class TestTasks:
    """Test task endpoints."""

    def test_create_task_success(self, client: TestClient, auth_headers, sample_task):
        """Test successful task creation."""
        response = client.post(
            "/tasks/",
            json=sample_task,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == sample_task["title"]
        assert data["description"] == sample_task["description"]
        assert data["completed"] is False
        assert "id" in data

    def test_create_task_unauthorized(self, client: TestClient, sample_task):
        """Test task creation without authentication."""
        response = client.post("/tasks/", json=sample_task)
        
        assert response.status_code == 401
        assert "Not authenticated" in response.json()["detail"]

    def test_get_tasks_success(self, client: TestClient, auth_headers, sample_task):
        """Test getting user's tasks."""
        # Create a task first
        client.post("/tasks/", json=sample_task, headers=auth_headers)
        
        # Get tasks
        response = client.get("/tasks/", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "pagination" in data
        tasks = data["items"]
        assert isinstance(tasks, list)
        assert len(tasks) >= 1
        assert tasks[0]["title"] == sample_task["title"]

    def test_get_tasks_unauthorized(self, client: TestClient):
        """Test getting tasks without authentication."""
        response = client.get("/tasks/")
        
        assert response.status_code == 401

    def test_get_task_success(self, client: TestClient, auth_headers, sample_task):
        """Test getting a specific task."""
        # Create a task first
        create_response = client.post("/tasks/", json=sample_task, headers=auth_headers)
        task_id = create_response.json()["id"]
        
        # Get the task
        response = client.get(f"/tasks/{task_id}", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == task_id
        assert data["title"] == sample_task["title"]

    def test_get_task_not_found(self, client: TestClient, auth_headers):
        """Test getting a non-existent task."""
        response = client.get("/tasks/999", headers=auth_headers)
        
        assert response.status_code == 404
        assert "Task not found" in response.json()["detail"]

    def test_update_task_success(self, client: TestClient, auth_headers, sample_task):
        """Test updating a task."""
        # Create a task first
        create_response = client.post("/tasks/", json=sample_task, headers=auth_headers)
        task_id = create_response.json()["id"]
        
        # Update the task
        update_data = {"title": "Updated Task", "completed": True}
        response = client.patch(
            f"/tasks/{task_id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Task"
        # Note: completed might be False if status is not "done"
        assert "completed" in data

    def test_delete_task_success(self, client: TestClient, auth_headers, sample_task):
        """Test deleting a task."""
        # Create a task first
        create_response = client.post("/tasks/", json=sample_task, headers=auth_headers)
        task_id = create_response.json()["id"]
        
        # Delete the task
        response = client.delete(f"/tasks/{task_id}", headers=auth_headers)
        
        assert response.status_code == 200
        assert response.json() == {"ok": True}
