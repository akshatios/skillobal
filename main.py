from fastapi import FastAPI
from core.routers import api_router
from auth.views.tokenauthentication import AccessTokenAuthenticatorMiddleware

from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(title="FastAPI Admin Panel")

# Token Authentication Middleware (add before CORS)
app.add_middleware(AccessTokenAuthenticatorMiddleware)

# CORS config
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Production me yaha apne frontend ka domain likhna
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)

@app.get("/")
def home():
    return {"message": "Go to /admin/login to login"}


