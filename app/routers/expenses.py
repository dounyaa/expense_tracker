from datetime import date
from fastapi import APIRouter, HTTPException, status, Depends
from app.schemas import ExpenseCreate, ExpenseResponse, ExpenseUpdate
from app.database import get_db
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import ExpenseDB, UserDB
from app.dependencies import get_current_user

router = APIRouter(
    prefix="/expenses",
)

@router.post("/", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED)
def create_expense(expense: ExpenseCreate, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)) -> ExpenseDB:
    new_expense = ExpenseDB(
        amount=expense.amount,
        category=expense.category,
        description=expense.description,
        date=date.today(),
        is_recurring=expense.is_recurring,
        user_id=current_user.id
    )
    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)
    return new_expense

@router.get("/", response_model=list[ExpenseResponse])
def list_all_expenses(category: str | None = None, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)) -> list[ExpenseDB]:
    statement = select(ExpenseDB).where(ExpenseDB.user_id == current_user.id)
    if category is not None:
        statement = statement.where(ExpenseDB.category == category)
    return list(db.scalars(statement))

@router.get("/{expense_id}", response_model=ExpenseResponse)
def get_expense(expense_id: int, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)) -> ExpenseDB:
    expense = get_owned_expense(db, expense_id, current_user.id)
    return expense

@router.put("/{expense_id}", response_model=ExpenseResponse)
def update_expense(expense_id: int, new_expense: ExpenseUpdate, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)) -> ExpenseDB:
    expense = get_owned_expense(db, expense_id, current_user.id)
    expense.amount = new_expense.amount
    expense.category = new_expense.category
    expense.description = new_expense.description
    db.commit()
    db.refresh(expense)
    return expense

@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(expense_id: int, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)) -> None:
    expense = get_owned_expense(db, expense_id, current_user.id)
    db.delete(expense)
    db.commit()

def get_owned_expense(db: Session, expense_id: int, user_id: int) -> ExpenseDB:
    expense = db.scalar(select(ExpenseDB).where(ExpenseDB.user_id == user_id, ExpenseDB.id == expense_id))
    if expense is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dépense introuvable")
    return expense