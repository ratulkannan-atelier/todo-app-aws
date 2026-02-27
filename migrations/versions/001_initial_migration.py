"""Initial migration - Create todos table

Revision ID: 001
Revises:
Create Date: 2024-01-15 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '001'
branch_labels = None
depends_on = None


def upgrade():
    # Create todos table
    op.create_table(
        'todos',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('completed', sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id')
    )
    # Create indexes for frequently filtered columns
    op.create_index(op.f('ix_todos_title'), 'todos', ['title'], unique=False)
    op.create_index(op.f('ix_todos_completed'), 'todos', ['completed'], unique=False)


def downgrade():
    # Drop indexes
    op.drop_index(op.f('ix_todos_completed'), table_name='todos')
    op.drop_index(op.f('ix_todos_title'), table_name='todos')
    # Drop table
    op.drop_table('todos')
