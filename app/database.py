from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from sqlalchemy.engine import Engine
import logging

# Initialize SQLAlchemy instance
db = SQLAlchemy()

logger = logging.getLogger(__name__)


def init_db(app):
    """
    Initialize the database with the Flask app.
    This sets up the database instance and creates tables if needed.
    """
    db.init_app(app)

    # Listen to before_cursor_execute events for connection health
    @event.listens_for(Engine, 'before_cursor_execute')
    def receive_before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
        """Log SQL queries in debug mode"""
        if app.debug:
            logger.debug(f"SQL Query: {statement}")


def create_tables(app):
    """
    Create all database tables if they don't exist.
    This is useful for initial setup and testing.
    """
    with app.app_context():
        db.create_all()
        logger.info("Database tables created/verified")


def drop_tables(app):
    """
    Drop all database tables.
    WARNING: This will delete all data. Use with caution.
    """
    with app.app_context():
        db.drop_all()
        logger.warning("All database tables dropped")


def check_database_health(app):
    """
    Check if the database connection is healthy.
    Returns True if connection is successful, False otherwise.
    """
    try:
        with app.app_context():
            # Execute a simple query to verify connection
            db.session.execute('SELECT 1')
            db.session.commit()
            logger.info("Database health check passed")
            return True
    except Exception as e:
        logger.error(f"Database health check failed: {str(e)}")
        return False
