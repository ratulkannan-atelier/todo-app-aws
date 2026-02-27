from flask import Flask
from flask_cors import CORS
from flask_migrate import Migrate
import logging
import sys

from app.config import get_config
from app.database import db, init_db


def create_app(config=None):
    """
    Flask application factory.

    This function creates and configures the Flask application instance.
    It initializes all extensions (SQLAlchemy, CORS, Migrate) and sets up
    error handlers and logging.

    Args:
        config: Optional configuration object. If not provided, uses get_config()

    Returns:
        Flask app instance
    """

    app = Flask(__name__)

    # Load configuration
    if config is None:
        config = get_config()
    app.config.from_object(config)

    # Configure logging to stdout for CloudWatch
    configure_logging(app)

    # Initialize extensions
    init_db(app)
    CORS(app)
    Migrate(app, db)

    # Register blueprints/routes
    from app.routes import register_routes
    register_routes(app)

    # Register error handlers
    register_error_handlers(app)

    # Create a CLI context for database operations
    register_cli_commands(app)

    return app


def configure_logging(app):
    """
    Configure logging to output to stdout.
    This is essential for AWS CloudWatch log capture.
    """

    # Remove default Flask logger handlers
    app.logger.handlers.clear()

    # Create a handler that outputs to stdout
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logging.INFO)

    # Create a formatter with timestamp and level
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    handler.setFormatter(formatter)

    # Add handler to Flask logger
    app.logger.addHandler(handler)
    app.logger.setLevel(logging.INFO)

    # Also configure werkzeug logger (Flask's underlying server)
    werkzeug_logger = logging.getLogger('werkzeug')
    werkzeug_logger.addHandler(handler)
    werkzeug_logger.setLevel(logging.INFO)

    # Log startup message
    app.logger.info(f"Flask application initialized. Environment: {app.config.get('FLASK_ENV', 'production')}")


def register_error_handlers(app):
    """
    Register error handlers for common HTTP errors.
    These handlers ensure all error responses are in JSON format.
    """

    @app.errorhandler(400)
    def bad_request(error):
        """Handle 400 Bad Request errors"""
        return {'error': 'Bad request', 'message': str(error)}, 400

    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 Not Found errors"""
        return {'error': 'Resource not found'}, 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        """Handle 405 Method Not Allowed errors"""
        return {'error': 'Method not allowed'}, 405

    @app.errorhandler(500)
    def internal_error(error):
        """
        Handle 500 Internal Server errors.
        Rolls back any pending database transactions.
        """
        app.logger.error(f"Internal server error: {str(error)}")
        db.session.rollback()
        return {'error': 'Internal server error'}, 500

    @app.errorhandler(Exception)
    def handle_exception(error):
        """Handle any unhandled exceptions"""
        app.logger.error(f"Unhandled exception: {str(error)}", exc_info=True)
        db.session.rollback()
        return {'error': 'Internal server error'}, 500


def register_cli_commands(app):
    """
    Register Flask CLI commands for database management.
    These commands can be run from the command line using 'flask' command.
    """

    @app.cli.command()
    def init_db_command():
        """Initialize the database tables"""
        from app.database import create_tables
        create_tables(app)
        print("Database initialized successfully!")

    @app.cli.command()
    def drop_db_command():
        """Drop all database tables (WARNING: Deletes all data)"""
        from app.database import drop_tables
        drop_tables(app)
        print("Database dropped successfully!")

    @app.cli.command()
    def check_db_health():
        """Check database connection health"""
        from app.database import check_database_health
        if check_database_health(app):
            print("✓ Database health check passed")
        else:
            print("✗ Database health check failed")
