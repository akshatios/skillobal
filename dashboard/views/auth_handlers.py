from fastapi import Depends
from auth.views.checkToken import get_current_admin
from dashboard.views.home import dashboard_home

async def get_dashboard(current_user: dict = Depends(get_current_admin)):
    """Protected dashboard endpoint - requires authentication"""
    result = await dashboard_home()
    result["authenticated_user"] = {
        "user_id": str(current_user["_id"]),
        "email": current_user.get("email", "N/A")
    }
    return result
