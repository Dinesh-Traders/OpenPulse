from sqlalchemy import Integer, String, Text, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Bookmark(Base):
    __tablename__ = "bookmarks"
    __table_args__ = (
        # A user can bookmark the same issue only once
        UniqueConstraint("user_id", "issue_github_id", name="uq_bookmark_user_issue"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # GitHub issue identifiers
    issue_github_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    issue_number: Mapped[int] = mapped_column(Integer, nullable=False)
    repo_full_name: Mapped[str] = mapped_column(String(200), nullable=False)   # owner/repo
    issue_title: Mapped[str] = mapped_column(String(500), nullable=False)
    issue_url: Mapped[str] = mapped_column(Text, nullable=False)
    issue_labels: Mapped[str | None] = mapped_column(Text, nullable=True)       # JSON string
    issue_language: Mapped[str | None] = mapped_column(String(100), nullable=True)

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationship back to user
    user: Mapped["User"] = relationship("User", back_populates="bookmarks")  # noqa: F821

    def __repr__(self) -> str:
        return f"<Bookmark id={self.id} user={self.user_id} issue={self.issue_github_id}>"
