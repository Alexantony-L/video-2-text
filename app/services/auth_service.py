from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.user import User
from app.models.schemas import UserCreate, UserLogin
from app.core.security import generate_token, hash_password, verify_password

def register_user(db: Session, user: UserCreate):
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already in use")

    hashed_pw = hash_password(user.password)
    new_user = User(name=user.name, email=user.email, password=hashed_pw)

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token = generate_token({"id": new_user.id, "email": new_user.email})

    return {
        "id": new_user.id,
        "name": new_user.name,
        "email": new_user.email,
        "token": token
    }

def login_user(db: Session, user: UserLogin):
    db_user = db.query(User).filter(User.email == user.email).first()
    if not db_user or not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = generate_token({"id": db_user.id, "email": db_user.email})

    return {
        "id": db_user.id,
        "name": db_user.name,
        "email": db_user.email,
        "token": token
    }
