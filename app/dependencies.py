from fastapi.security import OAuth2PasswordBearer
from app.security import decode_access_token
from fastapi import HTTPException, Depends, status
from app.models import UserDB
from app.database import get_db
from sqlalchemy.orm import Session
from sqlalchemy import select
from jwt import InvalidTokenError

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> UserDB:
    credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, 
                            detail="Could not validate credentials",
                            headers={"WWW-Authenticate": "Bearer"},)
    try:
        user_id = decode_access_token(token)
    except (InvalidTokenError, ValueError, TypeError):
        raise credentials_exception
    
    user = db.get(UserDB, user_id)
    if user is None:
        raise credentials_exception
    
    return user
