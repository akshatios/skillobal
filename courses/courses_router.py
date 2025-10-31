from fastapi import APIRouter, Depends
from auth.views.checkToken import get_current_admin

# Import handlers
from courses.views.course_curd.auth_handlers import (
    get_visible_courses_handler,
    get_top_courses_handler,
    delete_course_handler,
    update_course_handler,
    get_course_details_handler,
    get_all_courses_details_handler,
)
from courses.views.course_viedo.auth_handlers import (
    upload_video_handler,
    get_videos_handler,
    create_stream_handler,
    update_stream_handler,
    get_active_streams_handler,
    enroll_handler,
    get_enrolled_handler,
)
from courses.views.course_viedo.live_stream import websocket_endpoint
from courses.views.course_curd.create_courses import create_course

courses_router = APIRouter(prefix="/admin", tags=["Courses"])

# Course Routes
courses_router.add_api_route("/courses", get_visible_courses_handler, methods=["GET"])
courses_router.add_api_route("/courses/all", get_all_courses_details_handler, methods=["GET"])
courses_router.add_api_route("/courses/top", get_top_courses_handler, methods=["GET"])
courses_router.add_api_route("/courses/add", create_course, methods=["POST"], dependencies=[Depends(get_current_admin)])
courses_router.add_api_route("/courses/delete", delete_course_handler, methods=["DELETE"])
courses_router.add_api_route("/courses/update/{course_id}", update_course_handler, methods=["PUT"])
courses_router.add_api_route("/courses/details/{course_id}", get_course_details_handler, methods=["GET"])

# Video Routes
courses_router.add_api_route("/video/upload", upload_video_handler, methods=["POST"])
courses_router.add_api_route("/video/{course_id}", get_videos_handler, methods=["GET"])

# Live Stream Routes
courses_router.add_api_route("/live/create", create_stream_handler, methods=["POST"])
courses_router.add_api_route("/live/status", update_stream_handler, methods=["PUT"])
courses_router.add_api_route("/live/active", get_active_streams_handler, methods=["GET"])

# Enrollment Routes
courses_router.add_api_route("/enroll", enroll_handler, methods=["POST"])
courses_router.add_api_route("/enrolled/{user_id}", get_enrolled_handler, methods=["GET"])

# WebSocket Route
courses_router.add_websocket_route("/live/{stream_id}/ws", websocket_endpoint)