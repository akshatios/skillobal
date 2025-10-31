from fastapi import HTTPException
from pydantic import BaseModel, Field
from bson import ObjectId
from core.database import courses_collection
from typing import Optional

class UpdateCourseModel(BaseModel):
    course_id: str = Field(..., description="The ID of the course to update")
    title: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    rating: Optional[float] = Field(None, ge=0, le=5)
    price: Optional[float] = None
    visible: Optional[bool] = None
    instructor: Optional[str] = None
    cat_id: Optional[str] = None

async def update_course(course_id: str, course_data: UpdateCourseModel):
    """Handle PUT request to update a course by ID"""
    try:
        # Validate ObjectId format
        try:
            object_id = ObjectId(course_id)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid course ID format")

        # Check if course exists
        existing_course = await courses_collection.find_one({"_id": object_id})
        if not existing_course:
            raise HTTPException(status_code=404, detail="Course not found")

        # Build update data (only include non-None fields)
        update_data = {}
        if course_data.title is not None:
            update_data["title"] = course_data.title
        if course_data.description is not None:
            update_data["description"] = course_data.description
        if course_data.image_url is not None:
            update_data["image_url"] = course_data.image_url
        if course_data.rating is not None:
            update_data["rating"] = course_data.rating
        if course_data.price is not None:
            update_data["price"] = course_data.price
        if course_data.visible is not None:
            update_data["visible"] = course_data.visible
        if course_data.instructor is not None:
            update_data["instructor"] = course_data.instructor
        if course_data.cat_id is not None:
            update_data["cat_id"] = ObjectId(course_data.cat_id) if course_data.cat_id else None

        if not update_data:
            raise HTTPException(status_code=400, detail="No fields to update")

        # Update the course
        result = await courses_collection.update_one(
            {"_id": object_id},
            {"$set": update_data}
        )

        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Course not found")

        # Get updated course
        updated_course = await courses_collection.find_one({"_id": object_id})
        updated_course["_id"] = str(updated_course["_id"])
        if updated_course.get("cat_id"):
            updated_course["cat_id"] = str(updated_course["cat_id"])

        return {
            "success": True,
            "message": "Course updated successfully",
            "data": updated_course
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def update_course_by_model(course: UpdateCourseModel):
    """Handle PUT request to update a course using the model"""
    return await update_course(course.course_id, course)