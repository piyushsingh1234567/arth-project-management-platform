import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.routers import auth, projects, tasks, dashboard

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Project management platform with JWT authentication and centralized Policy-Based Access Control.",
)
origins = [origin.strip() for origin in settings.cors_allowed_origins.split(",") if origin.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
register_exception_handlers(app)
app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(tasks.router)
app.include_router(dashboard.router)

@app.get("/api/health", tags=["Health"])
def health():
    return {"status": "ok"}

# Standard API response envelope: {success, message, data} (or {success, message, data, errors}).
from fastapi.responses import JSONResponse
import json

@app.middleware("http")
async def standardize_api_responses(request, call_next):
    response = await call_next(request)
    if request.url.path in {"/docs", "/redoc", "/openapi.json"} or response.status_code == 204:
        return response
    if "application/json" not in response.headers.get("content-type", ""):
        return response
    body = b"".join([chunk async for chunk in response.body_iterator])
    try:
        payload = json.loads(body) if body else None
    except (json.JSONDecodeError, UnicodeDecodeError):
        return response
    if response.status_code < 400:
        wrapped = {"success": True, "message": "Request completed successfully", "data": payload}
    else:
        detail = payload.get("detail") if isinstance(payload, dict) else None
        message = detail if isinstance(detail, str) else "Request validation failed" if response.status_code == 422 else "The request could not be completed"
        wrapped = {"success": False, "message": message, "data": None, "errors": detail if detail is not None else payload}
    headers = {k: v for k, v in response.headers.items() if k.lower() not in {"content-length", "content-type", "transfer-encoding"}}
    return JSONResponse(content=wrapped, status_code=response.status_code, headers=headers)

# Keep the generated OpenAPI contract aligned with the runtime envelope.
from fastapi.openapi.utils import get_openapi

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    schema = get_openapi(title=app.title, version=app.version, description=app.description, routes=app.routes)
    for path_item in schema.get("paths", {}).values():
        for operation in path_item.values():
            if not isinstance(operation, dict):
                continue
            for status_code, response in operation.get("responses", {}).items():
                if status_code == "204":
                    continue
                content = (response.get("content") or {}).get("application/json")
                if not content:
                    continue
                original = content.get("schema", {})
                content["schema"] = {
                    "type": "object",
                    "required": ["success", "message", "data"],
                    "properties": {
                        "success": {"type": "boolean"},
                        "message": {"type": "string"},
                        "data": original,
                        "errors": {"nullable": True},
                    },
                }
    app.openapi_schema = schema
    return app.openapi_schema

app.openapi = custom_openapi
