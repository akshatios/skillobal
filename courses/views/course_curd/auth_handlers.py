from fastapi import Depends
from auth.views.checkToken import get_current_admin
from courses.views.course_curd.visible_courses import get_visible_courses
from courses.views.course_curd.top_courses import get_top_courses
from courses.views.course_curd.delete_courses import delete_course
from courses.views.course_curd.update_courses import update_course, UpdateCourseModel
from courses.views.course_curd.course_details import get_course_details
from courses.views.course_curd.all_courses_details import get_all_courses_details

async def get_visible_courses_handler(current_user: dict = Depends(get_current_admin)):
    """Protected endpoint - requires authentication"""
    result = await get_visible_courses()
    result["authenticated_user"] = {
        "user_id": str(current_user["_id"]),
        "email": current_user.get("email", "N/A")
    }
    return result

async def get_top_courses_handler(current_user: dict = Depends(get_current_admin)):
    """Protected endpoint - requires authentication"""
    result = await get_top_courses()
    result["authenticated_user"] = {
        "user_id": str(current_user["_id"]),
        "email": current_user.get("email", "N/A")
    }
    return result

async def delete_course_handler(course_id: str, current_user: dict = Depends(get_current_admin)):
    """Protected endpoint - requires authentication"""
    result = await delete_course(course_id)
    result["authenticated_user"] = {
        "user_id": str(current_user["_id"]),
        "email": current_user.get("email", "N/A")
    }
    return result

async def update_course_handler(course_id: str, course: UpdateCourseModel, current_user: dict = Depends(get_current_admin)):
    """Protected endpoint - requires authentication"""
    result = await update_course(course_id, course)
    result["authenticated_user"] = {
        "user_id": str(current_user["_id"]),
        "email": current_user.get("email", "N/A")
    }
    return result

async def get_course_details_handler(course_id: str, current_user: dict = Depends(get_current_admin)):
    """Protected endpoint - requires authentication"""
    result = await get_course_details(course_id)
    result["authenticated_user"] = {
        "user_id": str(current_user["_id"]),
        "email": current_user.get("email", "N/A")
    }
    return result

async def get_all_courses_details_handler(current_user: dict = Depends(get_current_admin)):
    """Protected endpoint - requires authentication"""
    result = await get_all_courses_details()
    result["authenticated_user"] = {
        "user_id": str(current_user["_id"]),
        "email": current_user.get("email", "N/A")
    }
    return result