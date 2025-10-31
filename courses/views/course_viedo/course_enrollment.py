# Course Enrollment - Handle student enrollment in courses
from fastapi import HTTPException
from pydantic import BaseModel
from bson import ObjectId
from core.database import courses_collection, users_collection

class EnrollmentModel(BaseModel):
    course_id: str
    user_id: str

async def enroll_student(enrollment: EnrollmentModel):
    """Enroll student in course"""
    try:
        # Check course exists
        course = await courses_collection.find_one({"_id": ObjectId(enrollment.course_id)})
        if not course:
            raise HTTPException(status_code=404, detail="Course not found")

        # Check if already enrolled
        user = await users_collection.find_one({
            "_id": ObjectId(enrollment.user_id),
            "enrolled_courses": ObjectId(enrollment.course_id)
        })
        if user:
            raise HTTPException(status_code=400, detail="Already enrolled")

        # Enroll student
        await users_collection.update_one(
            {"_id": ObjectId(enrollment.user_id)},
            {"$addToSet": {"enrolled_courses": ObjectId(enrollment.course_id)}}
        )

        # Update course enrollment count
        await courses_collection.update_one(
            {"_id": ObjectId(enrollment.course_id)},
            {"$inc": {"enrolled_students": 1}}
        )

        return {
            "success": True,
            "message": "Successfully enrolled in course"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def get_enrolled_courses(user_id: str):
    """Get user's enrolled courses"""
    try:
        user = await users_collection.find_one({"_id": ObjectId(user_id)})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        enrolled_course_ids = user.get("enrolled_courses", [])
        
        courses = []
        for course_id in enrolled_course_ids:
            course = await courses_collection.find_one({"_id": course_id})
            if course:
                course["_id"] = str(course["_id"])
                if course.get("cat_id"):
                    course["cat_id"] = str(course["cat_id"])
                courses.append(course)

        return {
            "success": True,
            "data": courses
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))