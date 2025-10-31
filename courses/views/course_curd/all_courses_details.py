from fastapi import HTTPException
from bson import ObjectId
from core.database import courses_collection

async def get_all_courses_details():
    """Get all courses with full details"""
    try:
        # Find all courses
        courses_cursor = courses_collection.find({})
        courses = await courses_cursor.to_list(length=None)
        
        if not courses:
            return {
                "success": True,
                "message": "No courses found",
                "data": []
            }
        
        # Convert ObjectIds to strings
        for course in courses:
            course["_id"] = str(course["_id"])
            if course.get("cat_id"):
                course["cat_id"] = str(course["cat_id"])
        
        return {
            "success": True,
            "message": f"Retrieved {len(courses)} courses successfully",
            "data": courses
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))