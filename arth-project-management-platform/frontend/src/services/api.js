import axios from "axios";
const api=axios.create({baseURL:import.meta.env.VITE_API_URL||"http://localhost:8000"});
api.interceptors.request.use(config=>{const token=localStorage.getItem("arth_token");if(token)config.headers.Authorization=`Bearer ${token}`;return config;});
api.interceptors.response.use(response=>{if(response.data&&typeof response.data==="object"&&response.data.success===true&&Object.prototype.hasOwnProperty.call(response.data,"data")){response.data=response.data.data;}return response;},error=>{
  const url=error.config?.url||"";
  if(error.response?.data?.success===false){const body=error.response.data;error.response.data={detail:body.message,errors:body.errors};}
  if(error.response?.status===401&&!url.endsWith("/api/auth/login")){
    localStorage.removeItem("arth_token");localStorage.removeItem("arth_user");
    window.dispatchEvent(new Event("arth:unauthorized"));
  }
  return Promise.reject(error);
});
export default api;
