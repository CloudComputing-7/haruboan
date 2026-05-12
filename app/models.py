from datetime import datetime

from sqlalchemy import JSON, Boolean, Date, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Subscriber(Base):
    __tablename__ = "subscribers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    audience: Mapped[str] = mapped_column(
        Enum("general", "developer", "security"), nullable=False, default="general"
    )
    unsubscribe_token: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)


class RawIssue(Base):
    __tablename__ = "raw_issues"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    url: Mapped[str] = mapped_column(String(2048), nullable=False, unique=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    content: Mapped[str | None] = mapped_column(Text)
    source: Mapped[str] = mapped_column(String(50), nullable=False)
    published_at: Mapped[datetime | None] = mapped_column(DateTime)
    crawled_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)

    digest: Mapped["IssueDigest | None"] = relationship("IssueDigest", back_populates="raw_issue", uselist=False)


class IssueDigest(Base):
    __tablename__ = "issue_digests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    raw_issue_id: Mapped[int] = mapped_column(Integer, ForeignKey("raw_issues.id"), nullable=False)
    primary_audience: Mapped[str] = mapped_column(
        Enum("general", "developer", "security"), nullable=False
    )
    priority_score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    digest_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)

    raw_issue: Mapped["RawIssue"] = relationship("RawIssue", back_populates="digest")


class DailyBrief(Base):
    __tablename__ = "daily_briefs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    brief_date: Mapped[datetime] = mapped_column(Date, nullable=False, unique=True)
    brief_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
