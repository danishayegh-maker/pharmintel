from datetime import datetime, timezone
from sqlalchemy import select
from .db import SessionLocal
from .models import Article, Notification
from .pubmed import search_recent, fetch_records
from .sources import biorxiv, clinicaltrials
from .analyzer import analyze
from .credibility import score as credibility_score, is_indexed, source_label
from .config import settings
from .notifier import dispatch as dispatch_notification, dispatch_to_subscribers


async def _gather_all_sources() -> list[dict]:
    """V3: merge PubMed + ClinicalTrials.gov + bioRxiv/medRxiv into one stream."""
    pubmed_records = await fetch_records(await search_recent())
    trial_records = await clinicaltrials.fetch_recent()
    preprint_records = await biorxiv.fetch_recent()
    return pubmed_records + trial_records + preprint_records


async def collect_and_analyze():
    records = await _gather_all_sources()
    db=SessionLocal(); created=0
    try:
        for raw in records:
            source = raw.get("source", "pubmed")
            if not raw["pmid"] or db.scalar(select(Article).where(Article.pmid==raw["pmid"])): continue
            cred = credibility_score(raw.get("journal"))
            # Only PubMed articles are filtered by journal credibility; trial
            # registrations and preprints are kept but clearly labeled instead.
            if source == "pubmed" and cred < settings.min_credibility_score: continue
            result=await analyze(raw)
            if result["relevance"] < 50: continue
            a=Article(**raw,article_type=result["article_type"],category=result["category"],
                relevance=result["relevance"],evidence_score=result["evidence_score"],
                importance_score=result["importance_score"],novelty_score=result["novelty_score"],
                clinical_relevance_score=result["clinical_relevance_score"],
                ai_summary=result["summary"],ai_analysis=result["analysis"],
                pico_population=result.get("pico_population"),pico_intervention=result.get("pico_intervention"),
                pico_comparison=result.get("pico_comparison"),pico_outcome=result.get("pico_outcome"),
                evidence_level=result.get("evidence_level"),
                credibility_score=cred,source_verified=is_indexed(source),
                analyzed_at=datetime.now(timezone.utc))
            db.add(a); db.flush()
            tag = "" if source == "pubmed" else f" [{source_label(source)}]"
            db.add(Notification(article_id=a.id,title="New pharmaceutical research"+tag,
                body=f"{a.title[:180]} — importance {a.importance_score:.0f}/100 · credibility {cred:.0f}/100"))
            await dispatch_notification(a)  # V4: global email/Telegram fan-out, source link always included
            await dispatch_to_subscribers(db, a)  # V8: per-user personalized fan-out
            created+=1
        db.commit()
    finally: db.close()
    return created
