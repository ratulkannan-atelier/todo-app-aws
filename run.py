"""
Flask application entry point.

This module creates and runs the Flask application. It should be used for:
1. Local development with `python run.py`
2. Gunicorn WSGI server in production with `gunicorn run:app`

For production deployment on AWS, use the start.sh script which:
1. Runs database migrations
2. Starts the application with gunicorn
"""

import os
from app import create_app


def main():
    """
    Create and run the Flask application.

    The application will:
    - Load configuration from environment variables
    - Initialize the database connection
    - Start the Flask development server on 0.0.0.0:PORT
    """

    # Create Flask app instance
    app = create_app()

    # Get configuration
    host = app.config.get('HOST', '0.0.0.0')
    port = app.config.get('PORT', 8080)
    debug = app.config.get('DEBUG', False)

    # Run the development server
    app.logger.info(f"Starting Flask application on {host}:{port}")
    app.logger.info(f"Debug mode: {debug}")
    app.logger.info("Press CTRL+C to stop the server")

    try:
        app.run(host=host, port=port, debug=debug)
    except KeyboardInterrupt:
        app.logger.info("Application stopped by user")
    except Exception as e:
        app.logger.error(f"Application error: {str(e)}", exc_info=True)
        raise


if __name__ == '__main__':
    main()
