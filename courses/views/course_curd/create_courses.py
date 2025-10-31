from fastapi import HTTPException, UploadFile, File, Form, Request
from pydantic import BaseModel, Field
from bson import ObjectId
from core.database import courses_collection
from courses.views.course_viedo.video_upload import upload_to_tencent_vod, upload_course_video
import uuid
from typing import Optional, Union

class CourseModel(BaseModel):
    title: str
    description: str
    image_url: str
    rating: float = Field(ge=0, le=5)
    price: float
    visible: bool = True
    instructor: str
    cat_id: str | None = None
    category: str | None = None
    licence_key: str | None = None
    content_language: str | None = None

async def create_course(
    title: str = Form(...),
    description: str = Form(...),
    image_url: str = Form(...),
    rating: float = Form(...),
    price: float = Form(...),
    instructor: str = Form(...),
    visible: bool = Form(True),
    cat_id: Optional[str] = Form(None),
    category: Optional[str] = Form(None),
    licence_key: Optional[str] = Form(None),
    content_language: Optional[str] = Form(None),
    video_title: Optional[str] = Form(None),
    video_description: Optional[str] = Form(None),
    video_file: Union[UploadFile, str, None] = File(None)
):
    """Create course with optional video upload"""
    try:
        new_course = {
            "title": title,
            "description": description,
            "image_url": image_url,
            "rating": rating,
            "price": price,
            "visible": visible,
            "instructor": instructor,
            "cat_id": ObjectId(cat_id) if cat_id and cat_id != "string" else None,
            "category": category,
            "licence_key": licence_key,
            "content_language": content_language,
            "videos": []
        }

        result = await courses_collection.insert_one(new_course)
        course_id = str(result.inserted_id)

        # If video file provided, upload it
        if video_file and hasattr(video_file, 'filename') and video_file.filename and video_title:
            file_content = await video_file.read()
            tencent_result = upload_to_tencent_vod(file_content, video_file.filename)
            
            video_data = {
                "video_id": str(uuid.uuid4()),
                "title": video_title,
                "description": video_description or "",
                "tencent_file_id": tencent_result["file_id"],
                "video_url": tencent_result["video_url"],
                "cover_url": tencent_result["cover_url"],
                "order": 1
            }
            
            await courses_collection.update_one(
                {"_id": ObjectId(course_id)},
                {"$push": {"videos": video_data}}
            )
            
            new_course["videos"] = [video_data]

        new_course["_id"] = course_id
        if new_course["cat_id"]:
            new_course["cat_id"] = str(new_course["cat_id"])

        return {
            "success": True,
            "message": "Course created successfully" + (" with video" if video_file else ""),
            "data": new_course
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))