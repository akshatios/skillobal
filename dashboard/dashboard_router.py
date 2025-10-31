from fastapi import APIRouter
from dashboard.views.auth_handlers import get_dashboard

dashboard_router = APIRouter(prefix="/admin", tags=["Dashboard"])

dashboard_router.add_api_route("/dashboard", get_dashboard, methods=["GET"])
