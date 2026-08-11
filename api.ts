export type Article={id:number;pmid:string;doi:string|null;title:string;abstract:string;journal:string|null;authors:string|null;publication_date:string|null;pubmed_url:string;article_type:string|null;category:string|null;relevance:number;evidence_score:number;importance_score:number;novelty_score:number;clinical_relevance_score:number;ai_summary:string|null;ai_analysis:string|null;pico_population:string|null;pico_intervention:string|null;pico_comparison:string|null;pico_outcome:string|null;evidence_level:string|null;source:string;credibility_score:number;source_verified:boolean;analyzed_at:string|null};
export type Notification={id:number;article_id:number;title:string;body:string;created_at:string;read:boolean};
export type ArticleFilters={q?:string;category?:string;source?:string;evidence_level?:string;min_importance?:number;limit?:number};
const API=process.env.NEXT_PUBLIC_API_URL||"http://localhost:8000";
export async function getArticles(filters:ArticleFilters={}){
  const params=new URLSearchParams();
  Object.entries(filters).forEach(([k,v])=>{if(v!==undefined&&v!=="")params.set(k,String(v));});
  const r=await fetch(`${API}/api/v1/articles?${params.toString()}`,{cache:"no-store"});
  if(!r.ok)throw new Error("API error");return r.json() as Promise<Article[]>
}
export async function getArticle(id:string){const r=await fetch(`${API}/api/v1/articles/${id}`,{cache:"no-store"});if(!r.ok)throw new Error("API error");return r.json() as Promise<Article>}
export async function getNotifications(){const r=await fetch(`${API}/api/v1/notifications`,{cache:"no-store"});if(!r.ok)throw new Error("API error");return r.json() as Promise<Notification[]>}
export async function getFilterOptions(){const r=await fetch(`${API}/api/v1/categories`,{cache:"no-store"});if(!r.ok)throw new Error("API error");return r.json() as Promise<{categories:string[];sources:string[]}>}
