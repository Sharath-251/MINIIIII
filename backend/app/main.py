from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.access import router as access_router
from app.api.account import router as account_router
from app.api.admin import router as admin_router
from app.api.auth import router as auth_router
from app.api.doctor_portal import router as doctor_portal_router
from app.api.doctors import router as doctors_router
from app.api.explain import router as explain_router
from app.api.federated import router as federated_router
from app.api.reports import router as reports_router
from app.api.shares import router as shares_router
from app.api.upload import router as upload_router

app = FastAPI(title="MediLens API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(access_router)
app.include_router(account_router)
app.include_router(admin_router)
app.include_router(auth_router)
app.include_router(doctor_portal_router)
app.include_router(doctors_router)
app.include_router(federated_router)
app.include_router(reports_router)
app.include_router(shares_router)
app.include_router(upload_router)
app.include_router(explain_router)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


_FRONTEND_DIST = Path(__file__).resolve().parents[2].parent / "frontend" / "dist"
if _FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=_FRONTEND_DIST / "assets"), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        index_file = _FRONTEND_DIST / "index.html"
        return FileResponse(index_file)


@app.get("/health")
def health_check():
    return {"status": "ok"}

