"""V3: bioRxiv / medRxiv preprint source.

Preprints are NOT peer reviewed, so anything coming from here is always
flagged source_verified=False downstream and clearly labeled in the UI/notification.
"""
import httpx
from datetime import date, timedelta

SERVERS = ["biorxiv", "medrxiv"]
PHARMA_KEYWORDS = (
    "pharmacology", "pharmaceutic", "drug delivery", "drug development",
    "pharmacokinetic", "pharmacodynamic", "medicinal chemistry", "toxicology",
)

async def fetch_recent(days: int = 2) -> list[dict]:
    end = date.today()
    start = end - timedelta(days=days)
    out = []
    async with httpx.AsyncClient(timeout=30) as client:
        for server in SERVERS:
            url = f"https://api.biorxiv.org/details/{server}/{start.isoformat()}/{end.isoformat()}/0"
            try:
                r = await client.get(url)
                r.raise_for_status()
                data = r.json()
            except Exception:
                continue
            for item in data.get("collection", []):
                title = item.get("title", "")
                abstract = item.get("abstract", "")
                text = f"{title} {abstract}".lower()
                if not any(k in text for k in PHARMA_KEYWORDS):
                    continue
                doi = item.get("doi")
                out.append({
                    "pmid": f"{server}:{doi}",  # no PMID for preprints; namespaced pseudo-id
                    "doi": doi,
                    "title": title,
                    "abstract": abstract,
                    "journal": f"{server} (preprint, not peer-reviewed)",
                    "authors": item.get("authors", ""),
                    "publication_date": item.get("date"),
                    "pubmed_url": f"https://doi.org/{doi}" if doi else "",
                    "source": server,
                })
    return out
