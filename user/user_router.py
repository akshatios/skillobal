from fastapi import APIRouter
from user.views.auth_handlers import get_users

user_router = APIRouter(prefix="/admin", tags=["User"])

user_router.add_api_route("/users", get_users, methods=["GET"])

