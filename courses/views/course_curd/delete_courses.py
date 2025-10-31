from fastapi import HTTPException
from pydantic import BaseModel, Field
from bson import ObjectId
from core.database import courses_collection

class DeleteCourseModel(BaseModel):
    course_id: str = Field(..., description="The ID of the course to delete")

async def delete_course(course_id: str):
    """Handle DELETE request to delete a course by ID"""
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

        # Delete the course
        result = await courses_collection.delete_one({"_id": object_id})

        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Course not found or already deleted")

        return {
            "success": True,
            "message": "Course deleted successfully",
            "data": {
                "deleted_course_id": course_id,
                "deleted_count": result.deleted_count
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def delete_course_by_model(course: DeleteCourseModel):
    """Handle DELETE request to delete a course using the model"""
    return await delete_course(course.course_id)
