import {createContext,useContext,useEffect,useState} from "react";
import api from "../services/api";
const AuthContext=createContext(null);
export function AuthProvider({children}){
  const [user,setUser]=useState(()=>{if(!localStorage.getItem("arth_token"))return null;try{return JSON.parse(localStorage.getItem("arth_user"))}catch{return null}});
  const [ready,setReady]=useState(()=>!localStorage.getItem("arth_token"));
  useEffect(()=>{const clear=()=>{localStorage.removeItem("arth_token");localStorage.removeItem("arth_user");setUser(null)};window.addEventListener("arth:unauthorized",clear);const token=localStorage.getItem("arth_token");if(!token){setReady(true);return()=>window.removeEventListener("arth:unauthorized",clear);}api.get("/api/auth/me").then(({data})=>{localStorage.setItem("arth_user",JSON.stringify(data));setUser(data)}).catch(clear).finally(()=>setReady(true));return()=>window.removeEventListener("arth:unauthorized",clear)},[]);
  const login=async(email,password)=>{const {data}=await api.post("/api/auth/login",{email,password});localStorage.setItem("arth_token",data.access_token);localStorage.setItem("arth_user",JSON.stringify(data.user));setUser(data.user);};
  const logout=async()=>{try{if(localStorage.getItem("arth_token"))await api.post("/api/auth/logout")}finally{localStorage.removeItem("arth_token");localStorage.removeItem("arth_user");setUser(null)}};
  return <AuthContext.Provider value={{user,login,logout,ready}}>{children}</AuthContext.Provider>;
}
export const useAuth=()=>useContext(AuthContext);
