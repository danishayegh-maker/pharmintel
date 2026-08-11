"""V2: Journal credibility scoring.

A curated allowlist of high-impact pharmaceutical / medical journals plus a
generic heuristic fallback so unknown-but-indexed journals still get a
reasonable (lower) score instead of being silently dropped.
"""

TOP_TIER = {
    "the new england journal of medicine", "nature", "science", "the lancet",
    "nature medicine", "nature reviews drug discovery", "jama",
    "journal of the american chemical society", "cell",
    "clinical pharmacology & therapeutics", "british journal of clinical pharmacology",
    "drug discovery today", "journal of medicinal chemistry",
    "pharmacological reviews", "clinical pharmacokinetics",
    "the aaps journal", "molecular pharmaceutics", "european journal of pharmaceutical sciences",
    "international journal of pharmaceutics", "toxicological sciences",
}

MID_TIER_HINTS = (
    "pharmacology", "pharmaceutic", "pharmacotherapy", "toxicology",
    "clinical pharmacy", "drug", "medicinal chemistry", "biopharm",
)


def score(journal: str | None) -> float:
    """Return a 0-100 credibility score for a journal name."""
    if not journal:
        return 30.0
    name = journal.strip().lower()
    if name in TOP_TIER:
        return 95.0
    if any(h in name for h in MID_TIER_HINTS):
        return 65.0
    return 40.0


# V3: per-source verification. PubMed = peer-reviewed & indexed.
# ClinicalTrials.gov = official government registry (not peer-reviewed, but
# authoritative for trial existence/status). Preprint servers = NOT peer-reviewed.
PEER_REVIEWED_SOURCES = {"pubmed"}
OFFICIAL_REGISTRY_SOURCES = {"clinicaltrials"}


def is_indexed(source: str) -> bool:
    return source in PEER_REVIEWED_SOURCES | OFFICIAL_REGISTRY_SOURCES


def source_label(source: str) -> str:
    return {
        "pubmed": "PubMed (peer-reviewed)",
        "clinicaltrials": "ClinicalTrials.gov (official registry)",
        "biorxiv": "bioRxiv (preprint, not peer-reviewed)",
        "medrxiv": "medRxiv (preprint, not peer-reviewed)",
    }.get(source, source)
