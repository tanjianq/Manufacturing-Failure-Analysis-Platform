from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr

router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


@router.post("/register")
def register(payload: RegisterRequest):
    # Placeholder endpoint for future JWT/user model integration.
    return {"message": "Registration scaffolded", "email": payload.email}


@router.post("/login")
def login(payload: LoginRequest):
    if not payload.password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Password is required")
    return {"access_token": "demo-token", "token_type": "bearer"}
