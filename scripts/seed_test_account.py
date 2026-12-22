"""Create the judges' test account: one list with done and open items.

Usage (from the project folder, after `alembic upgrade head`,
with DATABASE_URL pointing at the real database):
    python -m scripts.seed_test_account judge@example.com "a-strong-password"

Running it again for the same email does nothing, so it is safe to repeat.
"""

import sys

from sqlalchemy import select

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import Item, TodoList, User


def main(email: str, password: str) -> None:
    if len(password) < 8:
        sys.exit("Password must be at least 8 characters.")
    email = email.strip().lower()
    with SessionLocal() as db:
        if db.scalar(select(User).where(User.email == email)):
            print(f"{email} already exists; nothing changed.")
            return
        user = User(email=email, password_hash=hash_password(password))
        todo_list = TodoList(name="Weekend errands", owner=user)
        todo_list.items = [
            Item(text="Buy groceries", done=True),
            Item(text="Pay electricity bill", done=True),
            Item(text="Wash clothes", done=False),
            Item(text="Call grandma", done=False),
        ]
        db.add(user)
        db.commit()
        print(f"Created {email} with list '{todo_list.name}' (2 done, 2 open).")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
