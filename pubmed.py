import httpx
from bs4 import BeautifulSoup
from datetime import date, timedelta
from .config import settings

BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
QUERY = """(
pharmacology[Title/Abstract] OR pharmaceutical*[Title/Abstract] OR
"drug development"[Title/Abstract] OR "drug delivery"[Title/Abstract] OR
pharmaceutics[Title/Abstract] OR "medicinal chemistry"[Title/Abstract] OR
pharmacokinetics[Title/Abstract] OR pharmacodynamics[Title/Abstract] OR
"clinical pharmacy"[Title/Abstract] OR toxicology[Title/Abstract]
)"""

def _params(extra):
    p = {"tool":"pharmintel","email":settings.ncbi_email}
    if settings.ncbi_api_key: p["api_key"] = settings.ncbi_api_key
    p.update(extra)
    return p

async def search_recent(days=2, retmax=50):
    today=date.today(); start=today-timedelta(days=days)
    async with httpx.AsyncClient(timeout=30) as client:
        r=await client.get(BASE+"esearch.fcgi",params=_params({
            "db":"pubmed","term":QUERY,"datetype":"pdat",
            "mindate":start.isoformat(),"maxdate":today.isoformat(),
            "retmode":"json","retmax":retmax,"sort":"pub date"}))
        r.raise_for_status()
        return r.json()["esearchresult"]["idlist"]

async def fetch_records(pmids):
    if not pmids: return []
    async with httpx.AsyncClient(timeout=60) as client:
        r=await client.get(BASE+"efetch.fcgi",params=_params({
            "db":"pubmed","id":",".join(pmids),"retmode":"xml"}))
        r.raise_for_status()
    soup=BeautifulSoup(r.text,"xml"); out=[]
    for node in soup.find_all("PubmedArticle"):
        pmid_node=node.PubmedData.ArticleIdList.find("ArticleId",{"IdType":"pubmed"})
        if not pmid_node: continue
        pmid=pmid_node.get_text(strip=True)
        title=node.Article.MedlineCitation.Article.ArticleTitle
        abstract_node=node.Article.MedlineCitation.Article.Abstract
        parts=abstract_node.find_all("AbstractText") if abstract_node else []
        abstract=" ".join(x.get_text(" ",strip=True) for x in parts)
        journal=node.Article.MedlineCitation.Article.Journal.Title
        doi_node=node.PubmedData.ArticleIdList.find("ArticleId",{"IdType":"doi"})
        authors=[]
        al=node.Article.MedlineCitation.Article.AuthorList
        for a in al.find_all("Author") if al else []:
            last=a.LastName.get_text(strip=True) if a.LastName else ""
            initials=a.Initials.get_text(strip=True) if a.Initials else ""
            if last: authors.append(f"{last} {initials}".strip())
        pd=node.Article.MedlineCitation.Article.Journal.JournalIssue.PubDate
        out.append({
            "pmid":pmid,"doi":doi_node.get_text(strip=True) if doi_node else None,
            "title":title.get_text(" ",strip=True) if title else "",
            "abstract":abstract,"journal":journal.get_text(" ",strip=True) if journal else None,
            "authors":", ".join(authors),
            "publication_date":pd.get_text(" ",strip=True) if pd else None,
            "pubmed_url":f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/","source":"pubmed"})
    return out
