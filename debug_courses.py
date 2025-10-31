import asyncio
from core.database import courses_collection

async def debug_courses():
    print("Debugging courses collection...")
    
    # Check total courses
    total_courses = await courses_collection.count_documents({})
    print(f"Total courses in database: {total_courses}")
    
    # Check visible courses
    visible_courses = await courses_collection.count_documents({"visible": True})
    print(f"Visible courses: {visible_courses}")
    
    # Check all courses with their visible status
    all_courses = await courses_collection.find({}).to_list(length=100)
    print(f"\nAll courses:")
    for course in all_courses:
        print(f"  - {course.get('title', 'No Title')} | visible: {course.get('visible', 'Not Set')}")
    
    # Check if visible field exists
    courses_without_visible = await courses_collection.count_documents({"visible": {"$exists": False}})
    print(f"\nCourses without 'visible' field: {courses_without_visible}")

if __name__ == "__main__":
    asyncio.run(debug_courses())