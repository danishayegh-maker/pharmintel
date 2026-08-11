from datetime import datetime, timezone
from sqlalchemy import String, Text, DateTime, Float, Integer, Boolean, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from .db import Base

class Article(Base):
    __tablename__ = "articles"
    __table_args__ = (UniqueConstraint("pmid", name="uq_article_pmid"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pmid: Mapped[str] = mapped_column(String(32), index=True)
    doi: Mapped[str | None] = mapped_column(String(512), index=True, nullable=True)
    title: Mapped[str] = mapped_column(Text)
    abstract: Mapped[str] = mapped_column(Text, default="")
    journal: Mapped[str | None] = mapped_column(String(512), nullable=True)
    authors: Mapped[str | None] = mapped_column(Text, nullable=True)
    publication_date: Mapped[str | None] = mapped_column(String(64), nullable=True)
    pubmed_url: Mapped[str] = mapped_column(Text)
    article_type: Mapped[str | None] = mapped_column(String(128), nullable=True)
    category: Mapped[str | None] = mapped_column(String(128), nullable=True)
    relevance: Mapped[float] = mapped_column(Float, default=0)
    evidence_score: Mapped[float] = mapped_column(Float, default=0)
    importance_score: Mapped[float] = mapped_column(Float, default=0)
    novelty_score: Mapped[float] = mapped_column(Float, default=0)
    clinical_relevance_score: Mapped[float] = mapped_column(Float, default=0)
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_analysis: Mapped[str | None] = mapped_column(Text, nullable=True)
    # V5: structured pharmaceutical evidence extraction
    pico_population: Mapped[str | None] = mapped_column(Text, nullable=True)
    pico_intervention: Mapped[str | None] = mapped_column(Text, nullable=True)
    pico_comparison: Mapped[str | None] = mapped_column(Text, nullable=True)
    pico_outcome: Mapped[str | None] = mapped_column(Text, nullable=True)
    evidence_level: Mapped[str | None] = mapped_column(String(16), nullable=True)
    source: Mapped[str] = mapped_column(String(32), default="pubmed", index=True)
    credibility_score: Mapped[float] = mapped_column(Float, default=0)
    source_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    analyzed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class User(Base):
    # V8: authentication + per-user personalization
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    # comma-separated preference lists; simple by design for an MVP
    subscribed_categories: Mapped[str | None] = mapped_column(Text, nullable=True)
    subscribed_keywords: Mapped[str | None] = mapped_column(Text, nullable=True)
    min_importance: Mapped[float] = mapped_column(Float, default=0)
    telegram_chat_id: Mapped[str | None] = mapped_column(String(64), nullable=True)


class Notification(Base):
    __tablename__ = "notifications"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    article_id: Mapped[int] = mapped_column(Integer, index=True)
    title: Mapped[str] = mapped_column(Text)
    body: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    read: Mapped[bool] = mapped_column(Boolean, default=False)
