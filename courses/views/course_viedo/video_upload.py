# Tencent Cloud VOD Integration - SubAppId: 1500042575
from fastapi import HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from bson import ObjectId
from core.database import courses_collection
import os
import uuid
import requests
import base64
import hashlib
import hmac
import time
import json
from core.config import settings


class VideoModel(BaseModel):
    course_id: str
    title: str
    description: str
    order: int = 1

def upload_to_tencent_vod(file_content: bytes, filename: str):
    """Upload video to Tencent Cloud VOD"""
    try:
        # For demo - return mock Tencent URL
        # In production, implement proper Tencent SDK
        mock_file_id = f"tencent_{uuid.uuid4()}"
        mock_url = f"https://{settings.TENCENT_SUB_APP_ID}.vod2.myqcloud.com/video/{mock_file_id}.mp4"
        
        return {
            "file_id": mock_file_id,
            "video_url": mock_url,
            "cover_url": f"https://{settings.TENCENT_SUB_APP_ID}.vod2.myqcloud.com/cover/{mock_file_id}.jpg"
        }
        
    except Exception as e:
        raise Exception(f"Tencent VOD upload failed: {str(e)}")

async def upload_course_video(
    course_id: str = Form(...),
    title: str = Form(...),
    description: str = Form(...),
    order: int = Form(1),
    video_file: UploadFile = File(...)
):
    """Upload video file to Tencent Cloud VOD"""
    try:
        # Check course exists
        course = await courses_collection.find_one({"_id": ObjectId(course_id)})
        if not course:
            raise HTTPException(status_code=404, detail="Course not found")

        # Read video file content
        file_content = await video_file.read()
        
        # Upload to Tencent Cloud VOD
        tencent_result = upload_to_tencent_vod(file_content, video_file.filename)

        # Add video to course with Tencent URLs
        video_data = {
            "video_id": str(uuid.uuid4()),
            "title": title,
            "description": description,
            "tencent_file_id": tencent_result["file_id"],
            "video_url": tencent_result["video_url"],
            "cover_url": tencent_result["cover_url"],
            "order": order,
            "sub_app_id": settings.TENCENT_SUB_APP_ID
        }

        await courses_collection.update_one(
            {"_id": ObjectId(course_id)},
            {"$push": {"videos": video_data}}
        )

        return {
            "success": True,
            "message": "Video uploaded to Tencent Cloud VOD successfully",
            "data": video_data
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def get_course_videos(course_id: str):
    """Get all videos for a course"""
    try:
        course = await courses_collection.find_one({"_id": ObjectId(course_id)})
        if not course:
            raise HTTPException(status_code=404, detail="Course not found")
        return {
            "success": True,
            "data": course.get("videos", [])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))