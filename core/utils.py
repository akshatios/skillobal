from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta
from core.config import jwt_settings, security_settings

# Configure CryptContext with explicit bcrypt settings to avoid initialization issues
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12,  # Explicitly set rounds
    bcrypt__ident="2b"  # Use 2b variant which is more stable
)

# Hash password
def hash_password(password: str) -> str:
    # bcrypt has a 72-byte limit, so we truncate if necessary
    if len(password.encode('utf-8')) > 72:
        password = password.encode('utf-8')[:72].decode('utf-8', 'ignore')
    return pwd_context.hash(password)

# Verify password
def verify_password(password: str, hashed: str) -> bool:
    # Apply same truncation logic as hash_password for consistency
    if len(password.encode('utf-8')) > 72:
        password = password.encode('utf-8')[:72].decode('utf-8', 'ignore')
    return pwd_context.verify(password, hashed)

# Create JWT token
def create_access_token(data: dict, expires_delta: int = 60):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=expires_delta)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, jwt_settings.SECRET_KEY, algorithm=jwt_settings.ALGORITHM)

# Decode JWT token
def decode_token(token: str):
    return jwt.decode(token, jwt_settings.SECRET_KEY, algorithms=[jwt_settings.ALGORITHM])

# 💡 Sugar Value Enhanced Token Functions
# Create JWT token with sugar value (extra security layer)
def create_access_token_with_sugar(data: dict, expires_delta: int = 60):
    """ Sugar value = ek extra secret string/salt jo JWT generate aur verify karte waqt
    JWT_SECRET ke saath combine karte hain. Isse token aur secure ho jata hai
    (kyunki even agar JWT secret leak ho jaye toh bhi sugar value ke bina token decode nahi hoga). """

    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=expires_delta)
    to_encode.update({"exp": expire})
    
    # Combine JWT_SECRET with SUGAR_VALUE for enhanced security
    combined_secret = jwt_settings.SECRET_KEY + security_settings.SUGAR_VALUE
    return jwt.encode(to_encode, combined_secret, algorithm=jwt_settings.ALGORITHM)

# Decode JWT token with sugar value verification
def decode_token_with_sugar(token: str):
    """  Decode token using combined secret (JWT_SECRET + SUGAR_VALUE)"""
    combined_secret = jwt_settings.SECRET_KEY + security_settings.SUGAR_VALUE
    return jwt.decode(token, combined_secret, algorithms=[jwt_settings.ALGORITHM])
