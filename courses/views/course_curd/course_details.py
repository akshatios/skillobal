from fastapi import HTTPException
from bson import ObjectId
from core.database import courses_collection

async def get_course_details(course_id: str):
    """Get specific course details by ID"""
    try:
        # Validate ObjectId
        if not ObjectId.is_valid(course_id):
            raise HTTPException(status_code=400, detail="Invalid course ID format")
        
        # Find course by ID
        course = await courses_collection.find_one({"_id": ObjectId(course_id)})
        
        if not course:
            raise HTTPException(status_code=404, detail="Course not found")
        
        # Convert ObjectId to string
        course["_id"] = str(course["_id"])
        if course.get("cat_id"):
            course["cat_id"] = str(course["cat_id"])
        
        return {
            "success": True,
            "message": "Course details retrieved successfully",
            "data": course
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))