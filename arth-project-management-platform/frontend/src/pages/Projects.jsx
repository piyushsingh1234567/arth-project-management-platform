import {useCallback,useEffect,useState} from "react";
import {Link} from "react-router-dom";
import api from "../services/api";
export default function Projects(){
  const [items,setItems]=useState([]);const [name,setName]=useState("");const [description,setDescription]=useState("");const [error,setError]=useState("");const [loading,setLoading]=useState(true);const [creating,setCreating]=useState(false);
  const load=useCallback(async()=>{setLoading(true);try{const r=await api.get("/api/projects");setItems(r.data)}catch(e){setError(e.response?.data?.detail||"Could not load projects")}finally{setLoading(false)}},[]);
  useEffect(()=>{load()},[load]);
  async function create(e){e.preventDefault();setError("");setCreating(true);try{await api.post("/api/projects",{name,description});setName("");setDescription("");await load()}catch(e){setError(e.response?.data?.detail||"Could not create project")}finally{setCreating(false)}}
  return <><div className="section-head"><div><p className="eyebrow">YOUR WORK</p><h2>Projects</h2></div><span className="count">{items.length} projects</span></div>{error&&<p className="error">{error}</p>}
    <div className="two-col"><section className="panel"><h3>Create a project</h3><form onSubmit={create}><label>Project name<input required minLength="2" maxLength="160" value={name} onChange={e=>setName(e.target.value)} placeholder="e.g. Website redesign"/></label><label>Description<textarea maxLength="5000" value={description} onChange={e=>setDescription(e.target.value)} placeholder="What are you working on?"/></label><button className="primary" disabled={creating}>{creating?"Creating…":"Create project"}</button></form></section>
      <section className="project-list">{loading?<p className="muted">Loading projects…</p>:items.map(p=><Link className="project-card" to={`/projects/${p.id}`} key={p.id}><div className="project-icon">▦</div><div className="project-info"><h3>{p.name}</h3><p className="muted">{p.description||"No description yet"}</p><small>{p.owner?.name?`Owner: ${p.owner.name} · `:""}{p.members_count} members · {p.tasks_count} tasks</small><small>Created {new Date(p.created_at).toLocaleDateString()}</small></div><b>↗</b></Link>)}{!loading&&!items.length&&<div className="empty">No projects yet. Create your first project.</div>}</section>
    </div></>;
}
