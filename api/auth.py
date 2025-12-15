from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
import jwt
import time

router = APIRouter()

SECRET_KEY = "supersecret_curenova_key"
ALGORITHM = "HS256"

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")
_users = {}   # temporary in-memory DB


# ---------------- MODELS ----------------
class SignupIn(BaseModel):
    username: str
    password: str
    role: str


class AuthOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str


# ---------------- JWT UTILS ----------------
def create_token(data: dict):
    data = data.copy()
    data["exp"] = time.time() + 3600
    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str):
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


# ---------------- SIGNUP ----------------
@router.post("/signup")
async def signup(payload: SignupIn):
    if payload.username in _users:
        raise HTTPException(status_code=400, detail="User already exists")

    _users[payload.username] = {
        "password": payload.password,
        "role": payload.role
    }

    token = create_token({"username": payload.username, "role": payload.role})
    return AuthOut(access_token=token, role=payload.role)


# ---------------- LOGIN ----------------
@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = _users.get(form_data.username)

    if not user or user["password"] != form_data.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_token({"username": form_data.username, "role": user["role"]})
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user["role"]
    }


# ---------------- ROLE PROTECTOR ----------------
def require_role(allowed_roles: list):
    def wrapper(token: str = Depends(oauth2_scheme)):
        data = decode_token(token)
        role = data["role"]

        if role not in allowed_roles:
            raise HTTPException(status_code=403,
                                detail=f"Role '{role}' not allowed")

        return True
    return wrapper
