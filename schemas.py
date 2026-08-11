from datetime import datetime
from pydantic import BaseModel

class ArticleOut(BaseModel):
    id: int; pmid: str; doi: str | None; title: str; abstract: str
    journal: str | None; authors: str | None; publication_date: str | None
    pubmed_url: str; article_type: str | None; category: str | None
    relevance: float; evidence_score: float; importance_score: float
    novelty_score: float; clinical_relevance_score: float
    ai_summary: str | None; ai_analysis: str | None
    pico_population: str | None; pico_intervention: str | None
    pico_comparison: str | None; pico_outcome: str | None
    evidence_level: str | None
    source: str; credibility_score: float
    source_verified: bool; analyzed_at: datetime | None
    model_config = {"from_attributes": True}

class NotificationOut(BaseModel):
    id: int; article_id: int; title: str; body: str; created_at: datetime; read: bool
    model_config = {"from_attributes": True}

# V8: auth + subscription schemas
class UserCreate(BaseModel):
    email: str; password: str

class UserLogin(BaseModel):
    email: str; password: str

class TokenOut(BaseModel):
    access_token: str; token_type: str = "bearer"

class SubscriptionIn(BaseModel):
    subscribed_categories: str | None = None   # comma-separated
    subscribed_keywords: str | None = None     # comma-separated
    min_importance: float = 0
    telegram_chat_id: str | None = None

class SubscriptionOut(SubscriptionIn):
    email: str
    model_config = {"from_attributes": True}
