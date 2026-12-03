import {useState} from "react";
import {Link,useNavigate} from "react-router-dom";
import api from "../services/api";
import {useAuth} from "../context/AuthContext";
export function Login(){
 const [email,setEmail]=useState("");const [password,setPassword]=useState("");const [error,setError]=useState("");const [busy,setBusy]=useState(false);const {login}=useAuth();const nav=useNavigate();
 async function submit(e){e.preventDefault();setError("");setBusy(true);try{await login(email,password);nav("/")}catch(err){setError(err.response?.data?.detail||"Unable to sign in")}finally{setBusy(false)}}
 return <AuthFrame title="Welcome back" subtitle="Sign in to your workspace"><form onSubmit={submit}><label>Email<input type="email" required value={email} onChange={e=>setEmail(e.target.value)}/></label><label>Password<input type="password" required value={password} onChange={e=>setPassword(e.target.value)}/></label>{error&&<p className="error">{error}</p>}<button className="primary" disabled={busy}>{busy?"Signing in…":"Sign in"}</button></form><p>New here? <Link to="/register">Create an account</Link></p></AuthFrame>
}
export function Register(){
 const [name,setName]=useState("");const [email,setEmail]=useState("");const [password,setPassword]=useState("");const [confirm,setConfirm]=useState("");const [error,setError]=useState("");const [busy,setBusy]=useState(false);const nav=useNavigate();
 async function submit(e){e.preventDefault();setError("");if(password!==confirm){setError("Passwords do not match");return;}setBusy(true);try{await api.post("/api/auth/register",{name,email,password});nav("/login")}catch(err){setError(err.response?.data?.detail||"Registration failed")}finally{setBusy(false)}}
 return <AuthFrame title="Create your account" subtitle="Start organizing work with your team"><form onSubmit={submit}><label>Name<input required minLength="2" value={name} onChange={e=>setName(e.target.value)}/></label><label>Email<input type="email" required value={email} onChange={e=>setEmail(e.target.value)}/></label><label>Password<input type="password" minLength="8" maxLength="72" required value={password} onChange={e=>setPassword(e.target.value)}/></label><label>Confirm password<input type="password" minLength="8" required value={confirm} onChange={e=>setConfirm(e.target.value)}/></label>{error&&<p className="error">{error}</p>}<button className="primary" disabled={busy}>{busy?"Creating account…":"Create account"}</button></form><p>Already registered? <Link to="/login">Sign in</Link></p></AuthFrame>
}
function AuthFrame({title,subtitle,children}){return <div className="auth-page"><div className="auth-card"><div className="brand">ARTH<span>.</span></div><h1>{title}</h1><p className="muted">{subtitle}</p>{children}</div></div>}
