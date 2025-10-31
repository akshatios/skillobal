from jose import jwt
from fastapi import Request
from bson import ObjectId
from core.config import jwt_settings, security_settings
from starlette.responses import JSONResponse
from core.database import admins_collection
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.datastructures import MutableHeaders

class AccessTokenAuthenticatorMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip OPTIONS requests and excluded paths
        origin = request.headers.get('origin', '*')
        cors_headers = {
            "Access-Control-Allow-Origin": origin,
            "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
            "Access-Control-Allow-Headers": "Authorization, Content-Type, token",
            "Access-Control-Allow-Credentials": "true"
        }
        try:
            if request.method == "OPTIONS":
                return await call_next(request)
            
            excluded_paths = [
                "/",
                "/admin/login",
                "/docs",
                "/redoc",
                "/openapi.json"
            ]
            
            if any(request.url.path.startswith(path) for path in excluded_paths):
                return await call_next(request)
            if request.url.path in excluded_paths:
                return await call_next(request)

            # Extract token from Authorization header or token header
            token = None
            auth_header = request.headers.get("authorization")
            token_header = request.headers.get("token")
            if auth_header:
                if auth_header.lower().startswith("bearer "):
                    token = auth_header[7:]
                else:
                    token = auth_header
            elif token_header:
                token = token_header

            # Propagate token to 'token' header if missing
            if token and not token_header:
                headers = MutableHeaders(request.headers)
                headers["token"] = token
                request._headers = headers
                # Update scope headers for ASGI
                new_headers = []
                for key, value in headers.items():
                    new_headers.append((key.lower().encode(), value.encode()))
                request.scope["headers"] = new_headers

            if not token:
                return JSONResponse(
                    {"msg": "Token not present"},
                    status_code=401,
                    headers=cors_headers # Add CORS headers
                )
            
            try:
                # Use SUGAR_VALUE from .env (production method)
                decoded_token = jwt.decode(
                    token, jwt_settings.SUGAR_VALUE, algorithms=["HS256"]
                )
                print("✅ Token verified with SUGAR_VALUE from .env - Production ready!")
                
                # Check both _id and sub fields for user ID
                user_id = decoded_token.get("_id") or decoded_token.get("sub")
                request.state.userId = user_id
                user = await admins_collection.find_one({"_id": ObjectId(user_id)})
                if not user:
                    return JSONResponse({"msg": "no user found"}, status_code=404, headers=cors_headers)
            except jwt.ExpiredSignatureError:
                return JSONResponse({"msg": "Token has expired"}, status_code=401, headers=cors_headers)
            except jwt.InvalidTokenError:
                return JSONResponse({"msg": "Invalid token"}, status_code=401, headers=cors_headers)
            except Exception as e:
                return JSONResponse(
                    {"msg": "Something went wrong", "error": str(e)}, status_code=500, headers=cors_headers
                )

            response = await call_next(request)
            return response

        except Exception as e:
            return JSONResponse(
                {"msg": "Something went wrong", "error": str(e)},
                status_code=500,
                headers=cors_headers # Add CORS headers
            )
