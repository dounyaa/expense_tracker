from fastapi import APIRouter, HTTPException, status, Depends
from app.schemas import UserCreate, UserResponse
from app.models import UserDB
from app.database import get_db
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.security import hash_password
from sqlalchemy import select

router = APIRouter(
    prefix="/auth",
)

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user: UserCreate, db: Session = Depends(get_db)) -> UserDB:
    email = user.email.strip().lower()
    existing_user = db.scalar(select(UserDB).where(UserDB.email == email))

    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

    new_user = UserDB(
        email=email,
        hashed_password=hash_password(user.password),
    )

    try:
        db.add(new_user)
        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
            )

    db.refresh(new_user)
    return new_user
