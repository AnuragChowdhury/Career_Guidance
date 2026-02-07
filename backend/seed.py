import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.database import SessionLocal, engine, Base
from backend.models import User
from passlib.context import CryptContext

db = SessionLocal()
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

def seed():
    email = "test@example.com"
    user = db.query(User).filter(User.email == email).first()
    if not user:
        print("Creating default user...")
        hashed_password = pwd_context.hash("password")
        user = User(email=email, username="stranger_student", hashed_password=hashed_password)
        db.add(user)
        db.commit()
        print(f"User created with ID: {user.id}")
    else:
        print(f"User already exists with ID: {user.id}")

if __name__ == "__main__":
    seed()
