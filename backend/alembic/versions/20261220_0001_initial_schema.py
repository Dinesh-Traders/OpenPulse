"""Initial schema: users, bookmarks, contributions

Revision ID: 0001
Revises:
Create Date: 2026-12-20 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = '0001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ── users ────────────────────────────────────────────────────────────────
    op.create_table(
        'users',
        sa.Column('id',               sa.Integer(),     nullable=False),
        sa.Column('email',            sa.String(255),   nullable=True),
        sa.Column('username',         sa.String(100),   nullable=False),
        sa.Column('display_name',     sa.String(200),   nullable=True),
        sa.Column('avatar_url',       sa.Text(),        nullable=True),
        sa.Column('bio',              sa.Text(),        nullable=True),
        sa.Column('github_id',        sa.String(50),    nullable=True),
        sa.Column('google_id',        sa.String(100),   nullable=True),
        sa.Column('github_username',  sa.String(100),   nullable=True),
        sa.Column('github_url',       sa.Text(),        nullable=True),
        sa.Column('is_active',        sa.Boolean(),     nullable=False, server_default='true'),
        sa.Column('is_verified',      sa.Boolean(),     nullable=False, server_default='false'),
        sa.Column('created_at',       sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at',       sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('last_login_at',    sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_users_id',         'users', ['id'],         unique=False)
    op.create_index('ix_users_email',      'users', ['email'],      unique=True)
    op.create_index('ix_users_username',   'users', ['username'],   unique=True)
    op.create_index('ix_users_github_id',  'users', ['github_id'],  unique=True)
    op.create_index('ix_users_google_id',  'users', ['google_id'],  unique=True)

    # ── bookmarks ────────────────────────────────────────────────────────────
    op.create_table(
        'bookmarks',
        sa.Column('id',               sa.Integer(),   nullable=False),
        sa.Column('user_id',          sa.Integer(),   nullable=False),
        sa.Column('issue_github_id',  sa.Integer(),   nullable=False),
        sa.Column('issue_number',     sa.Integer(),   nullable=False),
        sa.Column('repo_full_name',   sa.String(200), nullable=False),
        sa.Column('issue_title',      sa.String(500), nullable=False),
        sa.Column('issue_url',        sa.Text(),      nullable=False),
        sa.Column('issue_labels',     sa.Text(),      nullable=True),
        sa.Column('issue_language',   sa.String(100), nullable=True),
        sa.Column('created_at',       sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', 'issue_github_id', name='uq_bookmark_user_issue'),
    )
    op.create_index('ix_bookmarks_id',              'bookmarks', ['id'],             unique=False)
    op.create_index('ix_bookmarks_user_id',         'bookmarks', ['user_id'],        unique=False)
    op.create_index('ix_bookmarks_issue_github_id', 'bookmarks', ['issue_github_id'], unique=False)

    # ── contribution_status enum ─────────────────────────────────────────────
    contribution_status = sa.Enum(
        'bookmarked', 'in_progress', 'pr_opened', 'pr_merged', 'abandoned',
        name='contribution_status',
    )
    contribution_status.create(op.get_bind(), checkfirst=True)

    # ── contributions ────────────────────────────────────────────────────────
    op.create_table(
        'contributions',
        sa.Column('id',               sa.Integer(),   nullable=False),
        sa.Column('user_id',          sa.Integer(),   nullable=False),
        sa.Column('issue_github_id',  sa.Integer(),   nullable=False),
        sa.Column('issue_number',     sa.Integer(),   nullable=False),
        sa.Column('repo_full_name',   sa.String(200), nullable=False),
        sa.Column('issue_title',      sa.String(500), nullable=False),
        sa.Column('issue_url',        sa.Text(),      nullable=False),
        sa.Column('issue_language',   sa.String(100), nullable=True),
        sa.Column('pr_url',           sa.Text(),      nullable=True),
        sa.Column('pr_number',        sa.Integer(),   nullable=True),
        sa.Column('status',           sa.Enum('bookmarked', 'in_progress', 'pr_opened', 'pr_merged', 'abandoned', name='contribution_status'), nullable=False, server_default='bookmarked'),
        sa.Column('notes',            sa.Text(),      nullable=True),
        sa.Column('started_at',       sa.DateTime(timezone=True), nullable=True),
        sa.Column('pr_opened_at',     sa.DateTime(timezone=True), nullable=True),
        sa.Column('pr_merged_at',     sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at',       sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at',       sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_contributions_id',              'contributions', ['id'],             unique=False)
    op.create_index('ix_contributions_user_id',         'contributions', ['user_id'],        unique=False)
    op.create_index('ix_contributions_issue_github_id', 'contributions', ['issue_github_id'], unique=False)


def downgrade() -> None:
    op.drop_table('contributions')
    op.drop_table('bookmarks')
    op.drop_table('users')
    sa.Enum(name='contribution_status').drop(op.get_bind(), checkfirst=True)
