from core.config import jwt_settings
from jose import jwt
from datetime import datetime, timedelta

def create_token(data: dict):
    try:
        # Use SUGAR_VALUE from .env file for enhanced security (production method)
        token = jwt.encode(data, jwt_settings.SUGAR_VALUE, algorithm="HS256")
        return token
    except Exception as e:
        raise ValueError(str("Error in token generation"))
