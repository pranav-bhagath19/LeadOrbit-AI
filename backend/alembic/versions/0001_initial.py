"""initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-12-07 00:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column("role", sa.String(length=50), nullable=False, server_default="reviewer"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=False)

    op.create_table(
        "reddit_posts",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("reddit_post_id", sa.String(length=64), nullable=False),
        sa.Column("subreddit", sa.String(length=64), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("body", sa.Text(), nullable=False, server_default=""),
        sa.Column("permalink", sa.String(length=512), nullable=False, server_default=""),
        sa.Column("score", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("num_comments", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at_post", sa.DateTime(timezone=True), nullable=False),
        sa.Column("collected_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("reddit_post_id"),
    )
    op.create_index(op.f("ix_reddit_posts_reddit_post_id"), "reddit_posts", ["reddit_post_id"], unique=False)
    op.create_index(op.f("ix_reddit_posts_subreddit"), "reddit_posts", ["subreddit"], unique=False)

    op.create_table(
        "applicant_profiles",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("post_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("degree", sa.String(length=255), nullable=True),
        sa.Column("gpa", sa.String(length=64), nullable=True),
        sa.Column("gre_score", sa.String(length=64), nullable=True),
        sa.Column("english_test", sa.String(length=128), nullable=True),
        sa.Column("target_country", sa.String(length=128), nullable=True),
        sa.Column("target_universities", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("intake", sa.String(length=128), nullable=True),
        sa.Column("work_experience", sa.Text(), nullable=True),
        sa.Column("research_experience", sa.Text(), nullable=True),
        sa.Column("extracted_data", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["post_id"], ["reddit_posts.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("post_id"),
    )
    op.create_index(op.f("ix_applicant_profiles_post_id"), "applicant_profiles", ["post_id"], unique=False)

    op.create_table(
        "lead_assessments",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("post_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("intent_category", sa.String(length=64), nullable=False),
        sa.Column("intent_score", sa.Integer(), nullable=False),
        sa.Column("relevance_score", sa.Float(), nullable=False),
        sa.Column("confidence_score", sa.Float(), nullable=False),
        sa.Column("urgency", sa.String(length=32), nullable=False),
        sa.Column("qualification_status", sa.String(length=32), nullable=False, server_default="pending"),
        sa.Column("explanation", sa.Text(), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["post_id"], ["reddit_posts.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("post_id"),
    )
    op.create_index(op.f("ix_lead_assessments_post_id"), "lead_assessments", ["post_id"], unique=False)
    op.create_index(
        op.f("ix_lead_assessments_intent_category"), "lead_assessments", ["intent_category"], unique=False
    )
    op.create_index(
        op.f("ix_lead_assessments_qualification_status"),
        "lead_assessments",
        ["qualification_status"],
        unique=False,
    )

    op.create_table(
        "response_drafts",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("post_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("draft_text", sa.Text(), nullable=False),
        sa.Column("quality_score", sa.Float(), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="draft"),
        sa.Column("edited_text", sa.Text(), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("reviewed_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["post_id"], ["reddit_posts.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["reviewed_by"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("post_id"),
    )
    op.create_index(op.f("ix_response_drafts_post_id"), "response_drafts", ["post_id"], unique=False)
    op.create_index(op.f("ix_response_drafts_status"), "response_drafts", ["status"], unique=False)

    op.create_table(
        "automation_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("workflow_name", sa.String(length=128), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("message", sa.Text(), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_automation_logs_workflow_name"), "automation_logs", ["workflow_name"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_automation_logs_workflow_name"), table_name="automation_logs")
    op.drop_table("automation_logs")
    op.drop_index(op.f("ix_response_drafts_status"), table_name="response_drafts")
    op.drop_index(op.f("ix_response_drafts_post_id"), table_name="response_drafts")
    op.drop_table("response_drafts")
    op.drop_index(op.f("ix_lead_assessments_qualification_status"), table_name="lead_assessments")
    op.drop_index(op.f("ix_lead_assessments_intent_category"), table_name="lead_assessments")
    op.drop_index(op.f("ix_lead_assessments_post_id"), table_name="lead_assessments")
    op.drop_table("lead_assessments")
    op.drop_index(op.f("ix_applicant_profiles_post_id"), table_name="applicant_profiles")
    op.drop_table("applicant_profiles")
    op.drop_index(op.f("ix_reddit_posts_subreddit"), table_name="reddit_posts")
    op.drop_index(op.f("ix_reddit_posts_reddit_post_id"), table_name="reddit_posts")
    op.drop_table("reddit_posts")
    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")
