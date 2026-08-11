"""V3: ClinicalTrials.gov source — newly registered/updated drug trials."""
import httpx
from datetime import date, timedelta

API = "https://clinicaltrials.gov/api/v2/studies"


async def fetch_recent(days: int = 2, page_size: int = 30) -> list[dict]:
    end = date.today()
    start = end - timedelta(days=days)
    params = {
        "query.term": "AREA[LastUpdatePostDate]RANGE[{},{}] AND AREA[StudyType]INTERVENTIONAL".format(
            start.isoformat(), end.isoformat()
        ),
        "pageSize": page_size,
        "fields": "NCTId,BriefTitle,BriefSummary,LeadSponsorName,LastUpdatePostDate,InterventionName",
    }
    out = []
    async with httpx.AsyncClient(timeout=30) as client:
        try:
            r = await client.get(API, params=params)
            r.raise_for_status()
            data = r.json()
        except Exception:
            return out
        for study in data.get("studies", []):
            proto = study.get("protocolSection", {})
            ident = proto.get("identificationModule", {})
            desc = proto.get("descriptionModule", {})
            sponsor = proto.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {}).get("name", "")
            nct_id = ident.get("nctId")
            if not nct_id:
                continue
            out.append({
                "pmid": f"ctgov:{nct_id}",
                "doi": None,
                "title": ident.get("briefTitle", ""),
                "abstract": desc.get("briefSummary", ""),
                "journal": f"ClinicalTrials.gov (sponsor: {sponsor})" if sponsor else "ClinicalTrials.gov",
                "authors": sponsor,
                "publication_date": None,
                "pubmed_url": f"https://clinicaltrials.gov/study/{nct_id}",
                "source": "clinicaltrials",
            })
    return out
