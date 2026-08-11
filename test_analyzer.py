from app.analyzer import fallback

def test_fallback_scores():
    x=fallback({"title":"Randomized clinical trial of a drug","abstract":"Patients received treatment."})
    assert x["category"]=="Clinical Pharmacy"
    for k in ["relevance","evidence_score","importance_score","novelty_score","clinical_relevance_score"]:
        assert 0 <= x[k] <= 100

def test_fallback_summary():
    x=fallback({"title":"Drug delivery nanoparticles","abstract":""})
    assert x["summary"]
