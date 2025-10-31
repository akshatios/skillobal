from fastapi import Depends
from auth.views.checkToken import get_current_admin
from user.views.list_users import list_users

async def get_users(current_user: dict = Depends(get_current_admin)):
    """Protected endpoint - requires authentication"""
    result = await list_users()
    result["authenticated_user"] = {
        "user_id": str(current_user["_id"]),
        "email": current_user.get("email", "N/A")
    }
    return result
