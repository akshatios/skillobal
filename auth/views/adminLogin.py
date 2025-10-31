from fastapi import HTTPException
from pydantic import BaseModel, EmailStr
from datetime import datetime
from core.database import users_collection, admins_collection
from core.utils import verify_password
from .createToken import create_token

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

async def admin_login(request: LoginRequest):
    """Admin login endpoint - verifies credentials and returns JWT token."""
    user = await users_collection.find_one({"email": request.email})
    if not user or not verify_password(request.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # On successful login
    now = datetime.utcnow()
    await admins_collection.update_one(
        {"_id": user["_id"]},  # Use _id instead of email for matching
        {
            # Logic to update the user document : use mongodb commands like $set, $setOnInsert, etc. 
            "$set": {
                "_id": user["_id"],  # Preserve the original _id
                "email": request.email,
                # Never store plain passwords; store the existing hash
                "password": user["password"],
                "last_login_at": now,
            },
            
            "$setOnInsert": {"created_at": now},
        },
        upsert=True,
    )

    token = create_token({"sub": str(user["_id"]), "email": user["email"]})
    return {"access_token": token, "token_type": "bearer"}
