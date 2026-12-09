import argparse
from app.database import sessionLocal
from sqlalchemy import select, update
from app.models import ExpenseDB, UserDB

def backfill_expenses(email: str) -> None:
    email = email.strip().lower()
    with sessionLocal.begin() as db:
        user = db.scalar(select(UserDB).where(UserDB.email == email))

        if user is None:
            raise ValueError("User not found")
        
        result = db.execute(update(ExpenseDB).where(ExpenseDB.user_id.is_(None)).values(user_id = user.id))
        print(f"{result.rowcount} expenses updated")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Assign existing expenses to a user.")
    parser.add_argument("--email", required=True, help="Email of the user who will own unassigned expenses.")
    args = parser.parse_args()

    backfill_expenses(args.email)