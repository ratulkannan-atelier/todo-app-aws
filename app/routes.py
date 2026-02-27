from flask import Blueprint, request, jsonify, current_app, render_template
from app.database import db
from app.models import Todo
from app.schemas import (
    TodoSchema,
    CreateTodoSchema,
    UpdateTodoSchema,
    validate_request_json
)


def register_routes(app):
    """
    Register all API routes with the Flask application.

    Routes registered:
    - GET / - Frontend UI
    - GET /health - Health check endpoint
    - GET /todos - Get all todos
    - GET /todos/<id> - Get a specific todo
    - POST /todos - Create a new todo
    - PUT /todos/<id> - Update a todo
    - DELETE /todos/<id> - Delete a todo
    """

    @app.route('/', methods=['GET'])
    def index():
        """Serve the frontend UI"""
        return render_template('index.html')

    @app.route('/health', methods=['GET'])
    def health_check():
        """
        Health check endpoint.

        This endpoint is used by AWS Application Load Balancer to verify
        that the application is running. It does not require a database
        connection to succeed.

        Returns:
            JSON response with status: healthy
            Status code: 200 OK
        """
        app.logger.info("Health check request")
        return jsonify({'status': 'healthy'}), 200

    @app.route('/todos', methods=['GET'])
    def get_todos():
        """
        Get all todos.

        Returns a list of all todos in the database, ordered by
        creation date (newest first).

        Query Parameters:
            completed (optional): Filter by completion status (true/false)

        Returns:
            JSON array of todo objects
            Status code: 200 OK
        """
        try:
            # Check for completion filter
            completed_filter = request.args.get('completed', None)

            if completed_filter is not None:
                # Convert string to boolean
                completed_filter = completed_filter.lower() in ('true', '1', 'yes')
                todos = Todo.query.filter_by(completed=completed_filter).order_by(
                    Todo.created_at.desc()
                ).all()
            else:
                todos = Todo.query.order_by(Todo.created_at.desc()).all()

            app.logger.info(f"Retrieved {len(todos)} todos")
            return jsonify([todo.to_dict() for todo in todos]), 200

        except Exception as e:
            app.logger.error(f"Error retrieving todos: {str(e)}", exc_info=True)
            return jsonify({'error': 'Failed to retrieve todos'}), 500

    @app.route('/todos/<int:todo_id>', methods=['GET'])
    def get_todo(todo_id):
        """
        Get a specific todo by ID.

        Args:
            todo_id: The ID of the todo to retrieve

        Returns:
            JSON object representing the todo
            Status code: 200 OK if found, 404 if not found
        """
        try:
            todo = Todo.query.get(todo_id)

            if todo is None:
                app.logger.warning(f"Todo {todo_id} not found")
                return jsonify({'error': 'Todo not found'}), 404

            app.logger.info(f"Retrieved todo {todo_id}")
            return jsonify(todo.to_dict()), 200

        except Exception as e:
            app.logger.error(f"Error retrieving todo {todo_id}: {str(e)}", exc_info=True)
            return jsonify({'error': 'Failed to retrieve todo'}), 500

    @app.route('/todos', methods=['POST'])
    def create_todo():
        """
        Create a new todo.

        Expected JSON request body:
        {
            "title": "string (required, max 200 chars)",
            "description": "string (optional)",
            "completed": "boolean (optional, default: false)"
        }

        Returns:
            JSON object representing the created todo with generated id
            Status code: 201 Created if successful, 400 Bad Request if validation fails
        """
        try:
            # Get JSON data from request
            data = request.get_json()

            if data is None:
                app.logger.warning("Create todo request with no JSON data")
                return jsonify({'error': 'Request body must be JSON'}), 400

            # Validate request data
            is_valid, result = validate_request_json(data, CreateTodoSchema)

            if not is_valid:
                app.logger.warning(f"Invalid todo creation data: {result}")
                return jsonify({'error': 'Validation failed', 'details': result}), 400

            # Create new todo
            todo = Todo(
                title=result['title'],
                description=result.get('description'),
                completed=result.get('completed', False)
            )

            db.session.add(todo)
            db.session.commit()

            app.logger.info(f"Created new todo with id {todo.id}")
            return jsonify(todo.to_dict()), 201

        except Exception as e:
            db.session.rollback()
            app.logger.error(f"Error creating todo: {str(e)}", exc_info=True)
            return jsonify({'error': 'Failed to create todo'}), 500

    @app.route('/todos/<int:todo_id>', methods=['PUT'])
    def update_todo(todo_id):
        """
        Update an existing todo.

        Args:
            todo_id: The ID of the todo to update

        Expected JSON request body (all fields optional):
        {
            "title": "string (max 200 chars)",
            "description": "string",
            "completed": "boolean"
        }

        Returns:
            JSON object representing the updated todo
            Status code: 200 OK if successful, 404 if not found, 400 if validation fails
        """
        try:
            # Find the todo
            todo = Todo.query.get(todo_id)

            if todo is None:
                app.logger.warning(f"Update request for non-existent todo {todo_id}")
                return jsonify({'error': 'Todo not found'}), 404

            # Get JSON data
            data = request.get_json()

            if data is None:
                app.logger.warning(f"Update todo {todo_id} request with no JSON data")
                return jsonify({'error': 'Request body must be JSON'}), 400

            # Validate request data
            is_valid, result = validate_request_json(data, UpdateTodoSchema)

            if not is_valid:
                app.logger.warning(f"Invalid todo update data for {todo_id}: {result}")
                return jsonify({'error': 'Validation failed', 'details': result}), 400

            # Update only provided fields
            if 'title' in result and result['title'] is not None:
                todo.title = result['title']

            if 'description' in result and result['description'] is not None:
                todo.description = result['description']

            if 'completed' in result and result['completed'] is not None:
                todo.completed = result['completed']

            db.session.commit()

            app.logger.info(f"Updated todo {todo_id}")
            return jsonify(todo.to_dict()), 200

        except Exception as e:
            db.session.rollback()
            app.logger.error(f"Error updating todo {todo_id}: {str(e)}", exc_info=True)
            return jsonify({'error': 'Failed to update todo'}), 500

    @app.route('/todos/<int:todo_id>', methods=['DELETE'])
    def delete_todo(todo_id):
        """
        Delete a todo.

        Args:
            todo_id: The ID of the todo to delete

        Returns:
            Empty response with 204 No Content if successful,
            404 Not Found if todo doesn't exist
        """
        try:
            # Find the todo
            todo = Todo.query.get(todo_id)

            if todo is None:
                app.logger.warning(f"Delete request for non-existent todo {todo_id}")
                return jsonify({'error': 'Todo not found'}), 404

            # Delete the todo
            db.session.delete(todo)
            db.session.commit()

            app.logger.info(f"Deleted todo {todo_id}")
            return '', 204

        except Exception as e:
            db.session.rollback()
            app.logger.error(f"Error deleting todo {todo_id}: {str(e)}", exc_info=True)
            return jsonify({'error': 'Failed to delete todo'}), 500
