#!/bin/bash

# AWS Startup Script for Flask Todo API
#
# This script is used to start the application on AWS EC2 instances.
# It performs the following steps:
# 1. Runs database migrations (creates/updates schema)
# 2. Starts the Flask application using gunicorn WSGI server
#
# Usage:
#   ./start.sh
#
# Environment variables expected:
#   - DATABASE_URL: Full database connection string (required)
#   - PORT: Port to run the application on (default: 8080)
#   - FLASK_ENV: Flask environment (default: production)

set -e  # Exit immediately if any command fails

echo "=========================================="
echo "Starting Flask Todo API"
echo "=========================================="

# Verify DATABASE_URL is set
if [ -z "$DATABASE_URL" ]; then
    echo "ERROR: DATABASE_URL environment variable is not set"
    exit 1
fi

echo "Database URL: ${DATABASE_URL:0:50}..." # Show first 50 chars for security

# Set default values for other variables
export PORT=${PORT:-8080}
export FLASK_ENV=${FLASK_ENV:-production}

echo "Port: $PORT"
echo "Environment: $FLASK_ENV"

# Run database migrations
# This creates/updates the database schema without data loss
echo ""
echo "Running database migrations..."
flask db upgrade

if [ $? -ne 0 ]; then
    echo "ERROR: Database migration failed"
    exit 1
fi

echo "✓ Database migrations completed successfully"

# Start the Flask application with gunicorn
# Configuration:
#   --bind 0.0.0.0:PORT     - Listen on all interfaces (required for ALB)
#   --workers 4             - Number of worker processes (adjust based on instance size)
#   --timeout 60            - Worker timeout in seconds
#   --access-logfile -      - Log access requests to stdout (for CloudWatch)
#   --error-logfile -       - Log errors to stderr (for CloudWatch)
#   run:app                 - WSGI application to run
echo ""
echo "Starting gunicorn WSGI server..."
echo "=========================================="

exec gunicorn \
    --bind 0.0.0.0:$PORT \
    --workers 4 \
    --timeout 60 \
    --access-logfile - \
    --error-logfile - \
    run:app
