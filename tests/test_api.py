"""
Unit tests for the Todo API

This module contains pytest-based unit tests for all API endpoints.
Tests use Flask's test client to make requests without starting a real server.

Run tests with:
    pytest tests/test_api.py -v
"""

import pytest
import json
from app import create_app
from app.config import TestingConfig
from app.database import db


@pytest.fixture
def app():
    """Create and configure a Flask app instance for testing"""
    app = create_app(config=TestingConfig())

    # Create tables in the in-memory database
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Create a test client for making requests"""
    return app.test_client()


class TestHealthCheck:
    """Tests for the health check endpoint"""

    def test_health_check_returns_200(self, client):
        """Test that health check returns 200 OK"""
        response = client.get('/health')
        assert response.status_code == 200

    def test_health_check_returns_json(self, client):
        """Test that health check returns JSON response"""
        response = client.get('/health')
        data = json.loads(response.data)
        assert data['status'] == 'healthy'


class TestGetTodos:
    """Tests for getting todos"""

    def test_get_empty_todos_list(self, client):
        """Test getting todos when none exist"""
        response = client.get('/todos')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data == []

    def test_get_todos_returns_json(self, client):
        """Test that get todos returns JSON list"""
        response = client.get('/todos')
        assert response.content_type == 'application/json'

    def test_get_todos_with_created_todo(self, client):
        """Test getting todos list with an existing todo"""
        # Create a todo first
        todo_data = {'title': 'Test Todo', 'description': 'Test'}
        client.post('/todos', json=todo_data)

        # Get todos
        response = client.get('/todos')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data) == 1
        assert data[0]['title'] == 'Test Todo'

    def test_get_todos_ordered_by_creation(self, client):
        """Test that todos are ordered by creation date (newest first)"""
        # Create multiple todos
        for i in range(3):
            todo_data = {'title': f'Todo {i}'}
            client.post('/todos', json=todo_data)

        response = client.get('/todos')
        data = json.loads(response.data)
        assert len(data) == 3
        # Newest first, so order should be reversed
        assert data[0]['title'] == 'Todo 2'
        assert data[2]['title'] == 'Todo 0'


class TestCreateTodo:
    """Tests for creating todos"""

    def test_create_todo_with_title_only(self, client):
        """Test creating a todo with just a title"""
        todo_data = {'title': 'Simple Todo'}
        response = client.post('/todos', json=todo_data)

        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['title'] == 'Simple Todo'
        assert data['description'] is None
        assert data['completed'] is False
        assert 'id' in data
        assert 'created_at' in data
        assert 'updated_at' in data

    def test_create_todo_with_all_fields(self, client):
        """Test creating a todo with all fields"""
        todo_data = {
            'title': 'Complete Todo',
            'description': 'This is a test todo with all fields',
            'completed': True
        }
        response = client.post('/todos', json=todo_data)

        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['title'] == 'Complete Todo'
        assert data['description'] == 'This is a test todo with all fields'
        assert data['completed'] is True

    def test_create_todo_missing_title(self, client):
        """Test that creating a todo without title returns 400"""
        todo_data = {'description': 'No title provided'}
        response = client.post('/todos', json=todo_data)

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_create_todo_empty_title(self, client):
        """Test that creating a todo with empty title returns 400"""
        todo_data = {'title': '', 'description': 'Empty title'}
        response = client.post('/todos', json=todo_data)

        assert response.status_code == 400

    def test_create_todo_title_too_long(self, client):
        """Test that creating a todo with title > 200 chars returns 400"""
        todo_data = {'title': 'x' * 201}
        response = client.post('/todos', json=todo_data)

        assert response.status_code == 400

    def test_create_todo_no_json(self, client):
        """Test that POST without JSON body returns 400"""
        response = client.post('/todos')

        assert response.status_code == 400

    def test_create_todo_generates_id(self, client):
        """Test that created todo gets an auto-generated ID"""
        todo_data = {'title': 'ID Test'}
        response = client.post('/todos', json=todo_data)
        data1 = json.loads(response.data)

        response = client.post('/todos', json=todo_data)
        data2 = json.loads(response.data)

        assert data1['id'] != data2['id']
        assert data1['id'] > 0


class TestGetTodoById:
    """Tests for getting a specific todo"""

    def test_get_existing_todo(self, client):
        """Test getting an existing todo by ID"""
        # Create a todo
        create_response = client.post('/todos', json={'title': 'Test Todo'})
        todo_id = json.loads(create_response.data)['id']

        # Get the todo
        response = client.get(f'/todos/{todo_id}')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['id'] == todo_id
        assert data['title'] == 'Test Todo'

    def test_get_nonexistent_todo(self, client):
        """Test that getting a non-existent todo returns 404"""
        response = client.get('/todos/99999')
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data

    def test_get_todo_returns_correct_fields(self, client):
        """Test that get todo returns all required fields"""
        create_response = client.post('/todos', json={
            'title': 'Field Test',
            'description': 'Testing fields',
            'completed': True
        })
        todo_id = json.loads(create_response.data)['id']

        response = client.get(f'/todos/{todo_id}')
        data = json.loads(response.data)

        required_fields = ['id', 'title', 'description', 'completed', 'created_at', 'updated_at']
        for field in required_fields:
            assert field in data


class TestUpdateTodo:
    """Tests for updating todos"""

    def test_update_todo_title(self, client):
        """Test updating a todo's title"""
        # Create a todo
        create_response = client.post('/todos', json={'title': 'Original'})
        todo_id = json.loads(create_response.data)['id']

        # Update title
        response = client.put(f'/todos/{todo_id}', json={'title': 'Updated'})
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['title'] == 'Updated'

    def test_update_todo_completed(self, client):
        """Test updating a todo's completed status"""
        # Create a todo
        create_response = client.post('/todos', json={'title': 'Test', 'completed': False})
        todo_id = json.loads(create_response.data)['id']

        # Update completed
        response = client.put(f'/todos/{todo_id}', json={'completed': True})
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['completed'] is True

    def test_update_todo_description(self, client):
        """Test updating a todo's description"""
        # Create a todo
        create_response = client.post('/todos', json={'title': 'Test'})
        todo_id = json.loads(create_response.data)['id']

        # Update description
        response = client.put(f'/todos/{todo_id}', json={'description': 'New description'})
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['description'] == 'New description'

    def test_update_todo_multiple_fields(self, client):
        """Test updating multiple fields at once"""
        # Create a todo
        create_response = client.post('/todos', json={'title': 'Original'})
        todo_id = json.loads(create_response.data)['id']

        # Update multiple fields
        update_data = {
            'title': 'Updated Title',
            'description': 'Updated Description',
            'completed': True
        }
        response = client.put(f'/todos/{todo_id}', json=update_data)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['title'] == 'Updated Title'
        assert data['description'] == 'Updated Description'
        assert data['completed'] is True

    def test_update_nonexistent_todo(self, client):
        """Test updating a non-existent todo returns 404"""
        response = client.put('/todos/99999', json={'title': 'Updated'})
        assert response.status_code == 404

    def test_update_todo_no_json(self, client):
        """Test updating without JSON body returns 400"""
        create_response = client.post('/todos', json={'title': 'Test'})
        todo_id = json.loads(create_response.data)['id']

        response = client.put(f'/todos/{todo_id}')
        assert response.status_code == 400

    def test_update_todo_invalid_title(self, client):
        """Test updating with invalid title returns 400"""
        create_response = client.post('/todos', json={'title': 'Test'})
        todo_id = json.loads(create_response.data)['id']

        # Empty title
        response = client.put(f'/todos/{todo_id}', json={'title': ''})
        assert response.status_code == 400

    def test_update_todo_preserves_other_fields(self, client):
        """Test that updating one field doesn't affect others"""
        # Create a todo
        create_response = client.post('/todos', json={
            'title': 'Original Title',
            'description': 'Original Description',
            'completed': False
        })
        todo_id = json.loads(create_response.data)['id']

        # Update only title
        client.put(f'/todos/{todo_id}', json={'title': 'New Title'})

        # Get the todo and verify other fields are unchanged
        response = client.get(f'/todos/{todo_id}')
        data = json.loads(response.data)
        assert data['title'] == 'New Title'
        assert data['description'] == 'Original Description'
        assert data['completed'] is False


class TestDeleteTodo:
    """Tests for deleting todos"""

    def test_delete_existing_todo(self, client):
        """Test deleting an existing todo"""
        # Create a todo
        create_response = client.post('/todos', json={'title': 'To Delete'})
        todo_id = json.loads(create_response.data)['id']

        # Delete the todo
        response = client.delete(f'/todos/{todo_id}')
        assert response.status_code == 204

        # Verify it's gone
        get_response = client.get(f'/todos/{todo_id}')
        assert get_response.status_code == 404

    def test_delete_nonexistent_todo(self, client):
        """Test deleting a non-existent todo returns 404"""
        response = client.delete('/todos/99999')
        assert response.status_code == 404

    def test_delete_todo_removes_from_list(self, client):
        """Test that deleted todo is removed from the list"""
        # Create two todos
        response1 = client.post('/todos', json={'title': 'Todo 1'})
        response2 = client.post('/todos', json={'title': 'Todo 2'})
        todo1_id = json.loads(response1.data)['id']
        todo2_id = json.loads(response2.data)['id']

        # Get list (should have 2)
        response = client.get('/todos')
        data = json.loads(response.data)
        assert len(data) == 2

        # Delete one
        client.delete(f'/todos/{todo1_id}')

        # Get list again (should have 1)
        response = client.get('/todos')
        data = json.loads(response.data)
        assert len(data) == 1
        assert data[0]['id'] == todo2_id


class TestErrorHandling:
    """Tests for error handling"""

    def test_invalid_route_returns_404(self, client):
        """Test that invalid routes return 404"""
        response = client.get('/invalid-route')
        assert response.status_code == 404

    def test_invalid_method_returns_405(self, client):
        """Test that invalid HTTP methods return 405"""
        response = client.patch('/todos/1')  # PATCH not allowed
        assert response.status_code == 405

    def test_error_responses_are_json(self, client):
        """Test that error responses are JSON"""
        response = client.get('/invalid')
        assert response.content_type == 'application/json'
        data = json.loads(response.data)
        assert 'error' in data
