from app.routers.auth import router as auth_router
from app.routers.complaints import router as complaints_router
from app.routers.staff import router as staff_router
from app.routers.admin import router as admin_router
from app.routers.comments import router as comments_router
from app.routers.notifications import router as notifications_router

__all__ = [
    "auth_router", "complaints_router", "staff_router",
    "admin_router", "comments_router", "notifications_router"
]
