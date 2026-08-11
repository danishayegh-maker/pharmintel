import json, httpx
from .config import settings

SYSTEM = """You are a scientific literature analyst specialized in pharmaceutical/medicinal chemistry.
Use ONLY supplied title/abstract/metadata. Never invent results, numbers, methods or clinical claims.
Return valid JSON with: article_type, category, relevance, evidence_score, importance_score,
novelty_score, clinical_relevance_score, summary, analysis,
pico_population, pico_intervention, pico_comparison, pico_outcome, evidence_level.
Scores are 0-100. evidence_level must be one of the Oxford CEBM levels:
"1a","1b","2a","2b","3a","3b","4","5" (1a = highest quality systematic review of RCTs,
5 = expert opinion / mechanistic reasoning only). If the study is not a clinical study
(e.g. pure chemistry/synthesis/in-vitro), set pico_* fields to "N/A" and evidence_level to "5".
If evidence is insufficient, say so explicitly instead of guessing."""

def fallback(article):
    text=(article["title"]+" "+article["abstract"]).lower()
    groups=[
        ("Clinical Pharmacy",["clinical","patient","trial","randomized"]),
        ("Pharmacology",["pharmacology","receptor","mechanism","pharmacodynamic"]),
        ("Pharmacokinetics",["pharmacokinetic","auc","clearance","bioavailability"]),
        ("Drug Delivery",["drug delivery","nanoparticle","liposome","formulation"]),
        ("Medicinal Chemistry",["synthesis","medicinal chemistry","compound","structure-activity"]),
        ("Toxicology",["toxicity","toxicology","adverse"])]
    category=next((c for c,ws in groups if any(w in text for w in ws)),"Pharmaceutical Sciences")
    article_type="RCT" if "random" in text else ("Review" if "review" in text else "Study")
    return {"article_type":article_type,"category":category,"relevance":80.0,
            "evidence_score":50.0,"importance_score":55.0,"novelty_score":50.0,
            "clinical_relevance_score":50.0,
            "summary":"Fallback analysis. Configure an LLM API key for full AI analysis.",
            "analysis":"The abstract was classified for pharmaceutical relevance. No unsupported scientific conclusion was generated.",
            "pico_population":"N/A (fallback analyzer)","pico_intervention":"N/A (fallback analyzer)",
            "pico_comparison":"N/A (fallback analyzer)","pico_outcome":"N/A (fallback analyzer)",
            "evidence_level":"5"}

async def analyze(article):
    if not settings.llm_api_key: return fallback(article)
    payload={"model":settings.llm_model,"temperature":0.1,
             "response_format":{"type":"json_object"},
             "messages":[{"role":"system","content":SYSTEM},
                         {"role":"user","content":json.dumps(article,ensure_ascii=False)}]}
    async with httpx.AsyncClient(timeout=90) as client:
        r=await client.post(settings.llm_base_url.rstrip("/")+"/chat/completions",
            headers={"Authorization":f"Bearer {settings.llm_api_key}"},json=payload)
        r.raise_for_status(); content=r.json()["choices"][0]["message"]["content"]
    result=json.loads(content)
    for k in ["relevance","evidence_score","importance_score","novelty_score","clinical_relevance_score"]:
        result[k]=max(0.0,min(100.0,float(result[k])))
    return result
