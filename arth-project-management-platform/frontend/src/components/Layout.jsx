import {Link,Outlet,useNavigate} from "react-router-dom";
import {useAuth} from "../context/AuthContext";
export default function Layout(){
 const {user,logout}=useAuth(); const nav=useNavigate();
 return <div className="shell"><aside><h2>ARTH<span>.</span></h2><p className="muted">WORKSPACE</p><Link to="/">Overview</Link><Link to="/projects">Projects</Link><Link to="/tasks">My tasks</Link><div className="side-bottom"><small>{user?.name}</small><button className="ghost" onClick={async()=>{await logout();nav("/login")}}>Log out</button></div></aside><main><header><div><small className="muted">PROJECT MANAGEMENT</small><h1>Workspace</h1></div><span className="avatar">{user?.name?.[0]?.toUpperCase()}</span></header><Outlet/></main></div>
}
