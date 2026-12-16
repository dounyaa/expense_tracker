from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import OAuth2PasswordRequestForm
from app.schemas import UserCreate, UserResponse, Token
from app.models import UserDB
from app.database import get_db
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.security import hash_password, verify_password, create_access_token, DUMMY_HASH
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

@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)) -> Token:
    email = form_data.username.strip().lower()
    existing_user = db.scalar(select(UserDB).where(UserDB.email == email))

    hashed_password = (existing_user.hashed_password if existing_user is not None else DUMMY_HASH)
    is_password_valid = verify_password(form_data.password, hashed_password)
    
    if existing_user is None or not is_password_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
            )
    
    access_token = create_access_token(existing_user.id)
    return Token(access_token=access_token)