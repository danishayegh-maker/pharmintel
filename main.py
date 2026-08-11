from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select, desc, func
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from .db import Base, engine, get_db
from .models import Article, Notification, User
from .schemas import (ArticleOut, NotificationOut, UserCreate, UserLogin, TokenOut,
    SubscriptionIn, SubscriptionOut)
from .pipeline import collect_and_analyze
from .config import settings
from .auth import hash_password, verify_password, create_access_token, get_current_user

scheduler=AsyncIOScheduler()

@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(bind=engine)
    scheduler.add_job(collect_and_analyze,"interval",minutes=settings.poll_interval_minutes,
        id="pubmed-poller",replace_existing=True)
    scheduler.start()
    yield
    scheduler.shutdown(wait=False)

app=FastAPI(title="PharmIntel AI API",version="0.1.0",lifespan=lifespan)

# CORS — required so the Next.js frontend can call the API from a different origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # tighten later if you know the exact frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health(): return {"status":"ok"}

@app.get("/api/v1/articles",response_model=list[ArticleOut])
def articles(limit:int=30,q:str|None=None,category:str|None=None,source:str|None=None,
             evidence_level:str|None=None,min_importance:float=0,db:Session=Depends(get_db)):
    # V6: search + filter
    stmt=select(Article)
    if q: stmt=stmt.where(Article.title.ilike(f"%{q}%") | Article.abstract.ilike(f"%{q}%"))
    if category: stmt=stmt.where(Article.category==category)
    if source: stmt=stmt.where(Article.source==source)
    if evidence_level: stmt=stmt.where(Article.evidence_level==evidence_level)
    if min_importance: stmt=stmt.where(Article.importance_score>=min_importance)
    stmt=stmt.order_by(desc(Article.created_at)).limit(max(1,min(limit,100)))
    return db.scalars(stmt).all()

@app.get("/api/v1/categories")
def categories(db:Session=Depends(get_db)):
    # V6: distinct filter values for building the UI filter bar
    cats=[c for (c,) in db.execute(select(Article.category).distinct()) if c]
    sources=[s for (s,) in db.execute(select(Article.source).distinct()) if s]
    return {"categories":sorted(cats),"sources":sorted(sources)}

@app.get("/api/v1/articles/{article_id}",response_model=ArticleOut)
def article(article_id:int,db:Session=Depends(get_db)):
    a=db.get(Article,article_id)
    if not a: raise HTTPException(404,"Article not found")
    return a

@app.get("/api/v1/notifications",response_model=list[NotificationOut])
def notifications(limit:int=30,db:Session=Depends(get_db)):
    return db.scalars(select(Notification).order_by(desc(Notification.created_at)).limit(max(1,min(limit,100)))).all()

@app.post("/api/v1/notifications/{notification_id}/read")
def mark_read(notification_id:int,db:Session=Depends(get_db)):
    n=db.get(Notification,notification_id)
    if not n: raise HTTPException(404,"Notification not found")
    n.read=True; db.commit(); return {"ok":True}

@app.get("/api/v1/analytics/trends")
def trends(days:int=30,db:Session=Depends(get_db)):
    # V7: analytics dashboard data — trending categories/sources + score averages
    since=datetime.now(timezone.utc)-timedelta(days=days)
    by_category=db.execute(select(Article.category,func.count(Article.id))
        .where(Article.created_at>=since).group_by(Article.category)
        .order_by(desc(func.count(Article.id)))).all()
    by_source=db.execute(select(Article.source,func.count(Article.id))
        .where(Article.created_at>=since).group_by(Article.source)
        .order_by(desc(func.count(Article.id)))).all()
    avg_scores=db.execute(select(func.avg(Article.importance_score),func.avg(Article.evidence_score),
        func.avg(Article.novelty_score),func.avg(Article.credibility_score))
        .where(Article.created_at>=since)).one()
    top_articles=db.scalars(select(Article).where(Article.created_at>=since)
        .order_by(desc(Article.importance_score)).limit(10)).all()
    return {
        "period_days":days,
        "by_category":[{"category":c or "Uncategorized","count":n} for c,n in by_category],
        "by_source":[{"source":s,"count":n} for s,n in by_source],
        "avg_importance":round(avg_scores[0] or 0,1),
        "avg_evidence":round(avg_scores[1] or 0,1),
        "avg_novelty":round(avg_scores[2] or 0,1),
        "avg_credibility":round(avg_scores[3] or 0,1),
        "top_articles":[{"id":a.id,"title":a.title,"importance_score":a.importance_score} for a in top_articles],
    }

@app.post("/api/v1/jobs/collect")
async def collect(): return {"created":await collect_and_analyze()}

# ---------------- V8: auth + personalized subscriptions ----------------

@app.post("/api/v1/auth/register", response_model=TokenOut)
def register(body: UserCreate, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.email == body.email)):
        raise HTTPException(400, "Email already registered")
    user = User(email=body.email, hashed_password=hash_password(body.password))
    db.add(user); db.commit()
    return TokenOut(access_token=create_access_token(user.email))

@app.post("/api/v1/auth/login", response_model=TokenOut)
def login(body: UserLogin, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == body.email))
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(401, "Invalid email or password")
    return TokenOut(access_token=create_access_token(user.email))

@app.get("/api/v1/subscriptions/me", response_model=SubscriptionOut)
def get_subscription(user: User = Depends(get_current_user)):
    return SubscriptionOut(email=user.email, subscribed_categories=user.subscribed_categories,
        subscribed_keywords=user.subscribed_keywords, min_importance=user.min_importance,
        telegram_chat_id=user.telegram_chat_id)

@app.put("/api/v1/subscriptions/me", response_model=SubscriptionOut)
def update_subscription(body: SubscriptionIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user.subscribed_categories = body.subscribed_categories
    user.subscribed_keywords = body.subscribed_keywords
    user.min_importance = body.min_importance
    user.telegram_chat_id = body.telegram_chat_id
    db.commit()
    return SubscriptionOut(email=user.email, subscribed_categories=user.subscribed_categories,
        subscribed_keywords=user.subscribed_keywords, min_importance=user.min_importance,
        telegram_chat_id=user.telegram_chat_id)
