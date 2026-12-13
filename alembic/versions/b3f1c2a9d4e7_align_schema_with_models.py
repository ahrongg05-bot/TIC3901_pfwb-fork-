"""align schema with models: ON DELETE rules, anchor_day, warn_at_percent, reminders unique key

Revision ID: b3f1c2a9d4e7
Revises:
Create Date: 2026-12-13

Replaces 91d259332284, which was never applied to any database.

- Foreign keys get the ON DELETE rules the models already declare, so deleting a
  user or an in-use category no longer fails with a 500.
- recurring_transactions.anchor_day keeps month-end bills on their real day.
- budgets.Warn_at_percent is renamed to warn_at_percent.
- reminders gets a unique key on (type, ref_id, due_date).

transactions.transaction_date (DATE) and description (TEXT) are left as they are:
the model was changed to match the database instead.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "b3f1c2a9d4e7"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# table, constraint, column, parent, ON DELETE rule
FKS = [
    ("transactions", "transactions_ibfk_1", "user_id", "users", "CASCADE"),
    ("transactions", "transactions_ibfk_2", "category_id", "categories", "SET NULL"),
    ("budgets", "budgets_ibfk_1", "user_id", "users", "CASCADE"),
    # budgets.category_id is NOT NULL, so deleting a category deletes its budgets.
    ("budgets", "budgets_ibfk_2", "category_id", "categories", "CASCADE"),
    ("recurring_transactions", "recurring_transactions_ibfk_1", "user_id", "users", "CASCADE"),
    (
        "recurring_transactions",
        "recurring_transactions_ibfk_2",
        "category_id",
        "categories",
        "SET NULL",
    ),
    ("analysis_results", "analysis_results_ibfk_1", "user_id", "users", "CASCADE"),
    ("analysis_results", "fk_analysis_category", "category_id", "categories", "SET NULL"),
]


def upgrade() -> None:
    for table, name, col, parent, rule in FKS:
        op.drop_constraint(name, table, type_="foreignkey")
        op.create_foreign_key(name, table, parent, [col], ["id"], ondelete=rule)

    op.add_column("recurring_transactions", sa.Column("anchor_day", sa.Integer(), nullable=True))
    op.execute(
        """
        UPDATE recurring_transactions SET anchor_day = DAY(next_date)
        WHERE frequency IN ('monthly', 'yearly') AND next_date IS NOT NULL
        """
    )

    op.alter_column(
        "budgets",
        "Warn_at_percent",
        new_column_name="warn_at_percent",
        existing_type=sa.Integer(),
        existing_nullable=True,
    )

    op.create_unique_constraint(
        "uq_reminders_type_ref_due", "reminders", ["type", "ref_id", "due_date"]
    )


def downgrade() -> None:
    op.drop_constraint("uq_reminders_type_ref_due", "reminders", type_="unique")

    op.alter_column(
        "budgets",
        "warn_at_percent",
        new_column_name="Warn_at_percent",
        existing_type=sa.Integer(),
        existing_nullable=True,
    )

    op.drop_column("recurring_transactions", "anchor_day")

    for table, name, col, parent, _ in FKS:
        op.drop_constraint(name, table, type_="foreignkey")
        op.create_foreign_key(name, table, parent, [col], ["id"])
