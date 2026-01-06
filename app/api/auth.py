from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.models.schemas import UserCreate, UserLogin, UserResponse
from app.services.auth_service import register_user, login_user
from app.core.db import get_db

router = APIRouter()

@router.post("/signup", response_model=UserResponse)
def signup(user: UserCreate, db: Session = Depends(get_db)):
    return register_user(db, user)

@router.post("/login", response_model=UserResponse)
def login(user: UserLogin, db: Session = Depends(get_db)):
    return login_user(db, user)
