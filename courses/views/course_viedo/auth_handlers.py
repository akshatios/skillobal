# Auth Handlers - Protected endpoints for video operations
from fastapi import Depends, UploadFile, File, Form, WebSocket
from auth.views.checkToken import get_current_admin
from .video_upload import upload_course_video, get_course_videos
from .live_stream import (
    create_live_stream, update_stream_status, get_active_streams,
    websocket_endpoint, LiveStreamModel, StreamStatusModel
)
from .course_enrollment import enroll_student, get_enrolled_courses, EnrollmentModel

# Video Upload Handlers
async def upload_video_handler(
    course_id: str = Form(...),
    title: str = Form(...),
    description: str = Form(...),
    order: int = Form(1),
    video_file: UploadFile = File(...),
    current_user: dict = Depends(get_current_admin)
):
    """Protected video upload - Admin only"""
    result = await upload_course_video(course_id, title, description, order, video_file)
    result["uploaded_by"] = {
        "user_id": str(current_user["_id"]),
        "email": current_user.get("email", "N/A")
    }
    return result

async def get_videos_handler(course_id: str, current_user: dict = Depends(get_current_admin)):
    """Protected get videos - Admin only"""
    result = await get_course_videos(course_id)
    result["requested_by"] = {
        "user_id": str(current_user["_id"]),
        "email": current_user.get("email", "N/A")
    }
    return result

# Live Stream Handlers
async def create_stream_handler(
    stream: LiveStreamModel, 
    current_user: dict = Depends(get_current_admin)
):
    """Protected stream creation - Admin only"""
    result = await create_live_stream(stream)
    result["created_by"] = {
        "user_id": str(current_user["_id"]),
        "email": current_user.get("email", "N/A")
    }
    return result

async def update_stream_handler(
    status: StreamStatusModel, 
    current_user: dict = Depends(get_current_admin)
):
    """Protected stream control - Admin only"""
    result = await update_stream_status(status)
    result["updated_by"] = {
        "user_id": str(current_user["_id"]),
        "email": current_user.get("email", "N/A")
    }
    return result

async def get_active_streams_handler():
    """Public endpoint - No auth required"""
    return await get_active_streams()

# Enrollment Handlers
async def enroll_handler(enrollment: EnrollmentModel):
    """Public enrollment - No auth required"""
    return await enroll_student(enrollment)

async def get_enrolled_handler(user_id: str):
    """Public get enrolled courses - No auth required"""
    return await get_enrolled_courses(user_id)

# WebSocket Handler - Moved to separate endpoint
# Use: ws://localhost:8000/admin/live/{stream_id}/ws
# This will be handled by FastAPI WebSocket routing