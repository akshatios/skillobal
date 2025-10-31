from fastapi import APIRouter
from slider.views.auth_handlers import get_slider_data

slider_router = APIRouter(prefix="/admin", tags=["Slider"])

slider_router.add_api_route("/slider", get_slider_data, methods=["GET"])
