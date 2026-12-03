import {useCallback,useEffect,useState} from "react";
import {Link} from "react-router-dom";
import api from "../services/api";
export default function Tasks(){
  const [data,setData]=useState({items:[],page:1,limit:10,total:0,total_pages:0});
  const [search,setSearch]=useState("");const [status,setStatus]=useState("");const [priority,setPriority]=useState("");const [projectId,setProjectId]=useState("");const [error,setError]=useState("");const [loading,setLoading]=useState(false);
  const load=useCallback(async(page=1)=>{setLoading(true);setError("");try{const r=await api.get("/api/tasks",{params:{page,limit:10,search:search||undefined,status:status||undefined,priority:priority||undefined,project_id:projectId||undefined}});setData(r.data)}catch(e){setError(e.response?.data?.detail||"Could not load tasks")}finally{setLoading(false)}},[search,status,priority,projectId]);
  useEffect(()=>{load(1)},[load]);
  return <><div className="section-head"><div><p className="eyebrow">TASK TRACKER</p><h2>All tasks</h2></div><span className="count">{data.total} results</span></div>
    <div className="filters"><input aria-label="Search tasks" placeholder="Search title or description…" value={search} onChange={e=>setSearch(e.target.value)}/><select aria-label="Filter by status" value={status} onChange={e=>setStatus(e.target.value)}><option value="">All statuses</option><option>Todo</option><option>In Progress</option><option>Completed</option></select><select aria-label="Filter by priority" value={priority} onChange={e=>setPriority(e.target.value)}><option value="">All priorities</option><option>Low</option><option>Medium</option><option>High</option></select><input aria-label="Project ID filter" type="number" min="1" placeholder="Project ID" value={projectId} onChange={e=>setProjectId(e.target.value)}/></div>
    {error&&<p className="error">{error}</p>}<section className="panel">{loading?<p className="muted">Loading tasks…</p>:data.items.map(t=><div className="task-row" key={t.id}><div className="task-main"><Link to={`/tasks/${t.id}`}><b>{t.title}</b></Link><p className="muted">{t.description}</p><small>Project #{t.project_id} · {t.priority} · {t.status} · {t.assignee?.name||"Unassigned"}</small></div><Link className="button-link" to={`/tasks/${t.id}`}>Details →</Link></div>)}{!loading&&!data.items.length&&<div className="empty">No matching tasks. Try changing your search or filters.</div>}
      <div className="pagination"><button className="ghost" disabled={data.page<=1||loading} onClick={()=>load(data.page-1)}>Previous</button><span>Page {data.page} of {Math.max(1,data.total_pages)}</span><button className="ghost" disabled={data.page>=data.total_pages||loading} onClick={()=>load(data.page+1)}>Next</button></div>
    </section></>;
}
