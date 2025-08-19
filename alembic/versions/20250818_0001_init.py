"""init db

Revision ID: 20250818_0001
Revises:
Create Date: 2025-08-18 17:00:00

"""
from alembic import op
import sqlalchemy as sa


# 版本标识
revision = '20250818_0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'model_providers',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('base_url', sa.String(255), nullable=False),
        sa.Column('api_key', sa.String(255), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.func.now())
    )

    op.create_table(
        'db_connections',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('conn_string', sa.String(255), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.func.now())
    )

    op.create_table(
        'datasets',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('db_connection_id', sa.Integer, sa.ForeignKey('db_connections.id', ondelete='CASCADE'), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.func.now())
    )

    op.create_table(
        'assistants',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('dataset_id', sa.Integer, sa.ForeignKey('datasets.id', ondelete='CASCADE'), nullable=False),
        sa.Column('model_provider_id', sa.Integer, sa.ForeignKey('model_providers.id', ondelete='SET NULL')),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.func.now())
    )

    op.create_table(
        'prompts',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('assistant_id', sa.Integer, sa.ForeignKey('assistants.id', ondelete='CASCADE'), nullable=False),
        sa.Column('purpose', sa.String(50), nullable=False),
        sa.Column('template', sa.Text, nullable=False),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.func.now())
    )

    op.create_table(
        'db_models',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('dataset_id', sa.Integer, sa.ForeignKey('datasets.id', ondelete='CASCADE'), nullable=False),
        sa.Column('ddl', sa.Text, nullable=False),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.func.now())
    )

    op.create_table(
        'glossary',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('dataset_id', sa.Integer, sa.ForeignKey('datasets.id', ondelete='CASCADE'), nullable=False),
        sa.Column('term', sa.String(100), nullable=False),
        sa.Column('definition', sa.Text),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.func.now())
    )

    op.create_table(
        'fewshots',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('dataset_id', sa.Integer, sa.ForeignKey('datasets.id', ondelete='CASCADE'), nullable=False),
        sa.Column('question', sa.Text, nullable=False),
        sa.Column('sql_example', sa.Text, nullable=False),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.func.now())
    )

    op.create_table(
        'query_logs',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('assistant_id', sa.Integer, sa.ForeignKey('assistants.id', ondelete='CASCADE'), nullable=False),
        sa.Column('question', sa.Text, nullable=False),
        sa.Column('generated_sql', sa.Text),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.func.now())
    )


def downgrade():
    op.drop_table('query_logs')
    op.drop_table('fewshots')
    op.drop_table('glossary')
    op.drop_table('db_models')
    op.drop_table('prompts')
    op.drop_table('assistants')
    op.drop_table('datasets')
    op.drop_table('db_connections')
    op.drop_table('model_providers')