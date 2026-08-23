import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import PROJECT_NAME, API_V1_STR, UPLOAD_DIR, engine, Base
import app.models

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=PROJECT_NAME,
    description="Enterprise REST API backend for Smart Campus Complaint Management",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
static_dir = os.path.join(BASE_DIR, "static")
templates_dir = os.path.join(BASE_DIR, "templates")

app.mount("/static", StaticFiles(directory=static_dir), name="static")
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

from app.routers.auth import router as auth_router
from app.routers.complaints import router as complaints_router
from app.routers.staff import router as staff_router
from app.routers.admin import router as admin_router
from app.routers.comments import router as comments_router
from app.routers.notifications import router as notifications_router

app.include_router(auth_router, prefix=API_V1_STR)
app.include_router(complaints_router, prefix=API_V1_STR)
app.include_router(staff_router, prefix=API_V1_STR)
app.include_router(admin_router, prefix=API_V1_STR)
app.include_router(comments_router, prefix=API_V1_STR)
app.include_router(notifications_router, prefix=API_V1_STR)

@app.get("/")
def serve_home():
    return FileResponse(os.path.join(templates_dir, "index.html"))

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": PROJECT_NAME, "version": "1.0.0"}
