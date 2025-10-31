from fastapi import Depends
from auth.views.checkToken import get_current_admin
from slider.views.home import slider_home

async def get_slider_data(current_user: dict = Depends(get_current_admin)):
    """Protected endpoint - Get total slider count and all slider information  -  Returns.   """
    result = await slider_home()
    result["authenticated_user"] = {
        "user_id": str(current_user["_id"]),
        "email": current_user.get("email", "N/A")
    }
    return result