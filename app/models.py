from app.database import db
from datetime import datetime


class Todo(db.Model):
    """
    Todo model representing a single todo item.

    Fields:
    - id: Unique identifier (primary key, auto-increment)
    - title: The todo title (required, max 200 characters)
    - description: Optional longer description (text field)
    - completed: Whether the todo is completed (boolean, default False)
    - created_at: Timestamp when the todo was created (auto-set)
    - updated_at: Timestamp when the todo was last updated (auto-update)
    """

    __tablename__ = 'todos'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(200), nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    completed = db.Column(db.Boolean, nullable=False, default=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    def __repr__(self):
        """String representation of the Todo instance"""
        return f'<Todo {self.id}: {self.title}>'

    def to_dict(self):
        """
        Convert the Todo instance to a dictionary for JSON serialization.
        Timestamps are converted to ISO format strings.
        """
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'completed': self.completed,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    def update(self, **kwargs):
        """
        Update the todo instance with provided fields.
        This method only updates fields that are provided.

        Args:
            **kwargs: Fields to update (title, description, completed)
        """
        allowed_fields = {'title', 'description', 'completed'}

        for key, value in kwargs.items():
            if key in allowed_fields and value is not None:
                setattr(self, key, value)

        # updated_at is automatically set by SQLAlchemy onupdate
        db.session.commit()
