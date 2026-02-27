-- Todo Application Database Schema
-- This file documents the database schema for the Todo API
--
-- In production, schema changes are managed by Flask-Migrate (Alembic)
-- and applied automatically via the start.sh script using 'flask db upgrade'
--
-- This SQL is provided as a reference only. Do not execute directly in production
-- unless you're setting up a new database manually.

-- Create todos table
CREATE TABLE IF NOT EXISTS todos (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT 'Unique identifier for each todo',
    title VARCHAR(200) NOT NULL COMMENT 'Todo title (required, max 200 characters)',
    description LONGTEXT COMMENT 'Optional longer description',
    completed BOOLEAN NOT NULL DEFAULT FALSE COMMENT 'Whether the todo is completed',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Timestamp when created',
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'Timestamp when last updated',
    KEY idx_title (title),
    KEY idx_completed (completed)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Table for storing todo items';

-- For PostgreSQL, use this schema instead:
--
-- CREATE TABLE IF NOT EXISTS todos (
--     id SERIAL PRIMARY KEY,
--     title VARCHAR(200) NOT NULL,
--     description TEXT,
--     completed BOOLEAN NOT NULL DEFAULT FALSE,
--     created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
--     updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
-- );
--
-- CREATE INDEX idx_title ON todos(title);
-- CREATE INDEX idx_completed ON todos(completed);
