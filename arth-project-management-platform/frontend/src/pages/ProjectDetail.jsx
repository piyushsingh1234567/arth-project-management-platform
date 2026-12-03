import {useCallback, useEffect, useState} from "react";
import {Link, useNavigate, useParams} from "react-router-dom";
import api from "../services/api";
import {useAuth} from "../context/AuthContext";

export default function ProjectDetail(){
  const {id}=useParams(); const navigate=useNavigate(); const {user}=useAuth();
  const [project,setProject]=useState(null); const [tasks,setTasks]=useState([]); const [members,setMembers]=useState([]);
  const [title,setTitle]=useState(""); const [description,setDescription]=useState(""); const [priority,setPriority]=useState("Medium");
  const [assignee,setAssignee]=useState(""); const [dueDate,setDueDate]=useState(""); const [email,setEmail]=useState("");
  const [editName,setEditName]=useState(""); const [editDescription,setEditDescription]=useState("");
  const [error,setError]=useState(""); const [busy,setBusy]=useState(false);
  const isOwner=project && project.owner_id===user?.id;
  const load=useCallback(async()=>{
    setError("");
    try { const [p,t,m]=await Promise.all([api.get(`/api/projects/${id}`),api.get(`/api/projects/${id}/tasks`),api.get(`/api/projects/${id}/members`)]);
      setProject(p.data);setEditName(p.data.name);setEditDescription(p.data.description||"");setTasks(t.data);setMembers(m.data);
    } catch(e){setError(e.response?.data?.detail||"Could not load project");}
  },[id]);
  useEffect(()=>{load()},[load]);
  async function addTask(e){e.preventDefault();setBusy(true);setError("");try{await api.post(`/api/projects/${id}/tasks`,{title,description,priority,assignee_id:assignee?Number(assignee):null,due_date:dueDate?new Date(`${dueDate}T23:59:00`).toISOString():null});setTitle("");setDescription("");setAssignee("");setDueDate("");setPriority("Medium");await load()}catch(e){setError(e.response?.data?.detail||"Task creation failed")}finally{setBusy(false)}}
  async function addMember(e){e.preventDefault();setBusy(true);setError("");try{await api.post(`/api/projects/${id}/members`,{email});setEmail("");await load()}catch(e){setError(e.response?.data?.detail||"Could not add member")}finally{setBusy(false)}}
  async function removeMember(member){if(!window.confirm(`Remove ${member.name} from this project? Their task assignments will be cleared.`))return;try{await api.delete(`/api/projects/${id}/members/${member.id}`);await load()}catch(e){setError(e.response?.data?.detail||"Could not remove member")}}
  async function updateProject(e){e.preventDefault();try{await api.put(`/api/projects/${id}`,{name:editName,description:editDescription});await load()}catch(e){setError(e.response?.data?.detail||"Could not update project")}}
  async function deleteProject(){if(!window.confirm("Delete this project and all its tasks? This cannot be undone."))return;try{await api.delete(`/api/projects/${id}`);navigate("/projects")}catch(e){setError(e.response?.data?.detail||"Could not delete project")}}
  async function updateStatus(task,status){try{await api.patch(`/api/tasks/${task.id}`,{status});await load()}catch(e){setError(e.response?.data?.detail||"Task update failed")}}
  if(!project)return <>{error?<p className="error">{error}</p>:<p>Loading project…</p>}</>;
  return <>
    <p className="eyebrow"><Link to="/projects">PROJECTS</Link> / #{project.id}</p>
    <div className="section-head"><div><h2>{project.name}</h2><p className="muted">{project.description||"No project description"}</p><small className="muted">Owner: {project.owner?.name||`User #${project.owner_id}`} · Created {new Date(project.created_at).toLocaleDateString()}</small></div>{isOwner&&<button className="ghost danger" onClick={deleteProject}>Delete project</button>}</div>
    {error&&<p className="error">{error}</p>}
    <div className="two-col">
      <section className="panel"><div className="section-head"><h3>Tasks</h3><span className="count">{tasks.length}</span></div>
        {tasks.map(t=><div className="task-row" key={t.id}><div className="task-main"><Link to={`/tasks/${t.id}`}><b>{t.title}</b></Link><p className="muted">{t.description}</p><small>{t.priority} · {t.status} · {t.assignee?.name||"Unassigned"}</small></div>{(t.created_by===user?.id||t.assignee_id===user?.id)?<select aria-label={`Status for ${t.title}`} value={t.status} onChange={e=>updateStatus(t,e.target.value)}><option>Todo</option><option>In Progress</option><option>Completed</option></select>:<span className="count">{t.status}</span>}</div>)}
        {!tasks.length&&<div className="empty">No tasks yet. Create the first task below.</div>}
        <hr/><h3>Create a task</h3><form onSubmit={addTask}><label>Title<input required minLength="2" value={title} onChange={e=>setTitle(e.target.value)} placeholder="Task title"/></label><label>Description<textarea required minLength="1" value={description} onChange={e=>setDescription(e.target.value)} placeholder="Describe what needs to be done"/></label><div className="form-grid"><label>Priority<select value={priority} onChange={e=>setPriority(e.target.value)}><option>Low</option><option>Medium</option><option>High</option></select></label><label>Assignee<select value={assignee} onChange={e=>setAssignee(e.target.value)}><option value="">Unassigned</option>{members.map(m=><option key={m.id} value={m.id}>{m.name}</option>)}</select></label></div><label>Due date<input type="date" value={dueDate} onChange={e=>setDueDate(e.target.value)}/></label><button className="primary" disabled={busy}>Create task</button></form>
      </section>
      <section className="panel"><div className="section-head"><h3>Project members</h3><span className="count">{members.length}</span></div>
        {members.map(m=><div className="member" key={m.id}><span className="avatar">{m.name[0]?.toUpperCase()}</span><div><b>{m.name}{m.id===project.owner_id?" · Owner":""}</b><small>{m.email}</small></div>{isOwner&&m.id!==project.owner_id&&<button className="ghost danger" onClick={()=>removeMember(m)}>Remove</button>}</div>)}
        {isOwner&&<><hr/><h3>Add an existing user</h3><form onSubmit={addMember}><label>Email address<input type="email" required value={email} onChange={e=>setEmail(e.target.value)} placeholder="person@example.com"/></label><button className="primary" disabled={busy}>Add member</button></form><p className="hint">Only the project owner can manage members. The person must register before they can be added.</p><hr/><h3>Edit project</h3><form onSubmit={updateProject}><label>Project name<input required minLength="2" value={editName} onChange={e=>setEditName(e.target.value)}/></label><label>Description<textarea value={editDescription} onChange={e=>setEditDescription(e.target.value)}/></label><button className="primary">Save changes</button></form></>}
      </section>
    </div>
  </>;
}
