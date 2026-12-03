import {BrowserRouter,Routes,Route,Navigate} from "react-router-dom";
import {AuthProvider,useAuth} from "./context/AuthContext";
import Protected from "./components/Protected";import Layout from "./components/Layout";
import {Login,Register} from "./pages/Auth";import Dashboard from "./pages/Dashboard";import Projects from "./pages/Projects";import ProjectDetail from "./pages/ProjectDetail";import Tasks from "./pages/Tasks";import TaskDetail from "./pages/TaskDetail";
function RoutesView(){const {user}=useAuth();return <Routes><Route path="/login" element={user?<Navigate to="/"/>:<Login/>}/><Route path="/register" element={user?<Navigate to="/"/>:<Register/>}/><Route element={<Protected><Layout/></Protected>}><Route path="/" element={<Dashboard/>}/><Route path="/projects" element={<Projects/>}/><Route path="/projects/:id" element={<ProjectDetail/>}/><Route path="/tasks" element={<Tasks/>}/><Route path="/tasks/:id" element={<TaskDetail/>}/></Route><Route path="*" element={<Navigate to={user?"/":"/login"}/>}/></Routes>}
export default function App(){return <AuthProvider><BrowserRouter><RoutesView/></BrowserRouter></AuthProvider>}
