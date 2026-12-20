from sqlalchemy import Integer, String, Text, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class ContributionStatus(str, enum.Enum):
    bookmarked  = "bookmarked"   # saved for later
    in_progress = "in_progress"  # user has started working
    pr_opened   = "pr_opened"    # PR submitted
    pr_merged   = "pr_merged"    # PR accepted and merged
    abandoned   = "abandoned"    # user gave up


class Contribution(Base):
    __tablename__ = "contributions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # GitHub issue identifiers
    issue_github_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    issue_number: Mapped[int] = mapped_column(Integer, nullable=False)
    repo_full_name: Mapped[str] = mapped_column(String(200), nullable=False)
    issue_title: Mapped[str] = mapped_column(String(500), nullable=False)
    issue_url: Mapped[str] = mapped_column(Text, nullable=False)
    issue_language: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # PR details (filled in when status reaches pr_opened / pr_merged)
    pr_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    pr_number: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # Tracking
    status: Mapped[ContributionStatus] = mapped_column(
        SAEnum(ContributionStatus, name="contribution_status"),
        default=ContributionStatus.bookmarked,
        nullable=False,
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    started_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    pr_opened_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    pr_merged_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationship back to user
    user: Mapped["User"] = relationship("User", back_populates="contributions")  # noqa: F821

    def __repr__(self) -> str:
        return f"<Contribution id={self.id} user={self.user_id} status={self.status}>"
