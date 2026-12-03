import {useEffect,useState} from "react";
import {Link} from "react-router-dom";
import api from "../services/api";
import {useAuth} from "../context/AuthContext";

export default function Dashboard(){
  const {user}=useAuth();const [stats,setStats]=useState(null);const [projects,setProjects]=useState([]);const [tasks,setTasks]=useState([]);const [error,setError]=useState("");const [loading,setLoading]=useState(true);
  useEffect(()=>{Promise.all([api.get("/api/dashboard/stats"),api.get("/api/projects"),api.get("/api/tasks",{params:{page:1,limit:5}})]).then(([s,p,t])=>{setStats(s.data);setProjects(p.data.slice(0,4));setTasks(t.data.items)}).catch(e=>setError(e.response?.data?.detail||"Could not load dashboard")).finally(()=>setLoading(false))},[]);
  const cards=[["Total projects","total_projects"],["Active projects","active_projects"],["Total tasks","total_tasks"],["Completed tasks","completed_tasks"],["Pending tasks","pending_tasks"]];
  return <><div className="welcome"><div><p className="eyebrow">YOUR OVERVIEW</p><h2>Good work starts with a clear plan, {user?.name?.split(" ")[0]||"there"}.</h2><p className="muted">A snapshot of projects and tasks you can access.</p></div><div className="welcome-mark">✳</div></div>
    {error&&<p className="error">{error}</p>}<div className="stats">{cards.map(([label,key])=><div className="stat" key={key}><span>{label}</span><strong>{loading?"—":stats?.[key]??0}</strong><small>Across your workspace</small></div>)}</div>
    <div className="two-col dashboard-cols"><section className="panel"><div className="section-head"><h3>Recent projects</h3><Link to="/projects">View all →</Link></div>{projects.map(p=><Link className="project-card compact" to={`/projects/${p.id}`} key={p.id}><div className="project-icon">▦</div><div><h3>{p.name}</h3><p className="muted">{p.tasks_count} tasks · {p.members_count} members</p></div><b>↗</b></Link>)}{!loading&&!projects.length&&<div className="empty">No projects yet. <Link to="/projects">Create your first project.</Link></div>}</section>
      <section className="panel"><div className="section-head"><h3>Recent tasks</h3><Link to="/tasks">View all →</Link></div>{tasks.map(t=><Link className="task-row task-link" to={`/tasks/${t.id}`} key={t.id}><div><b>{t.title}</b><p className="muted">{t.priority} · {t.status}</p></div><span className="muted">#{t.id}</span></Link>)}{!loading&&!tasks.length&&<div className="empty">No tasks yet. Create a project to get started.</div>}</section></div>
  </>;
}
