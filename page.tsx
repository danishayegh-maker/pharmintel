const API=process.env.NEXT_PUBLIC_API_URL||"http://localhost:8000";

type Trends={period_days:number;by_category:{category:string;count:number}[];
  by_source:{source:string;count:number}[];avg_importance:number;avg_evidence:number;
  avg_novelty:number;avg_credibility:number;top_articles:{id:number;title:string;importance_score:number}[]};

async function getTrends():Promise<Trends>{
  const r=await fetch(`${API}/api/v1/analytics/trends`,{cache:"no-store"});
  if(!r.ok)throw new Error("API error");return r.json();
}

function Bar({label,count,max}:{label:string;count:number;max:number}){
  const pct=max?Math.round((count/max)*100):0;
  return <div style={{marginBottom:8}}>
    <div style={{display:"flex",justifyContent:"space-between",fontSize:13}}><span>{label}</span><b>{count}</b></div>
    <div style={{background:"#eee",height:8,borderRadius:4}}><div style={{width:`${pct}%`,background:"#3a6",height:8,borderRadius:4}}/></div>
  </div>;
}

export default async function Analytics(){
  const t=await getTrends();
  const maxCat=Math.max(1,...t.by_category.map(c=>c.count));
  const maxSrc=Math.max(1,...t.by_source.map(s=>s.count));
  return <main className="wrap">
    <header><div className="brand">Pharm<span>Intel</span> AI — Analytics</div><div className="muted">Trends over last {t.period_days} days</div></header>
    <div className="scores" style={{marginBottom:24}}>
      <div className="score">Avg Importance<b>{t.avg_importance}</b></div>
      <div className="score">Avg Evidence<b>{t.avg_evidence}</b></div>
      <div className="score">Avg Novelty<b>{t.avg_novelty}</b></div>
      <div className="score">Avg Credibility<b>{t.avg_credibility}</b></div>
    </div>
    <h2>Top categories</h2>
    {t.by_category.map(c=><Bar key={c.category} label={c.category} count={c.count} max={maxCat}/>)}
    <h2>By source</h2>
    {t.by_source.map(s=><Bar key={s.source} label={s.source} count={s.count} max={maxSrc}/>)}
    <h2>Highest-impact articles</h2>
    <ol>{t.top_articles.map(a=><li key={a.id}><a href={`/article/${a.id}`}>{a.title}</a> — {a.importance_score.toFixed(0)}/100</li>)}</ol>
  </main>;
}
