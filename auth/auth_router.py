from fastapi import APIRouter
from auth.views.adminLogin import admin_login
from auth.views.checkAdmin import create_default_admin

auth_router = APIRouter(prefix="/admin", tags=["Admin"])

# Create default admin if not exists
@auth_router.on_event("startup")
async def startup_create_default_admin():
    await create_default_admin()

auth_router.add_api_route("/login", admin_login, methods=["POST"])

