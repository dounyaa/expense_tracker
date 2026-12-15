from pydantic import BaseModel, Field, EmailStr
from datetime import date


class ExpenseCreate(BaseModel):
    amount : float = Field(gt=0.0)
    category : str = Field(min_length=3, max_length=25)
    description : str = Field(min_length=3, max_length=50)
    is_recurring : bool = Field(default=False)

class ExpenseResponse(BaseModel):
    id : int
    amount : float
    category : str
    description : str
    date : date
    is_recurring : bool = Field(default=False)

    model_config = {"from_attributes": True}

class ExpenseUpdate(BaseModel):
    amount : float = Field(gt=0.0)
    category : str = Field(min_length=3, max_length=25)
    description : str = Field(min_length=3, max_length=50)
    
class UserCreate(BaseModel):
    email: EmailStr
    password : str = Field(min_length=8, max_length=128)
    

class UserResponse(BaseModel):
    id : int
    email : EmailStr

    model_config = {"from_attributes": True}

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"