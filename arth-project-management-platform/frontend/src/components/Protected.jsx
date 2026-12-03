import {Navigate} from "react-router-dom";
import {useAuth} from "../context/AuthContext";
export default function Protected({children}){const {user,ready}=useAuth();if(!ready)return <div className="auth-page"><p>Restoring your session…</p></div>;return user?children:<Navigate to="/login" replace/>;}
