"""
Create admin user
"""
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from shared.database.connection import get_db
from sqlalchemy.orm import Session
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from passlib.context import CryptContext
from datetime import datetime

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Import User model (simplified for script)
class User:
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True)
    hashed_password = Column(String)
    full_name = Column(String)
    is_active = Column(Boolean, default=True)

def create_admin(email: str, password: str, full_name: str = "Admin User"):
    """Create admin user"""
    db = next(get_db())
    try:
        # Check if user exists
        from sqlalchemy import text
        result = db.execute(text("SELECT id FROM users WHERE email = :email"), {"email": email})
        if result.fetchone():
            print(f"User {email} already exists")
            return
        
        # Create user
        hashed_password = pwd_context.hash(password)
        db.execute(
            text("""
                INSERT INTO users (email, hashed_password, full_name, is_active, created_at, updated_at)
                VALUES (:email, :hashed_password, :full_name, :is_active, :created_at, :updated_at)
            """),
            {
                "email": email,
                "hashed_password": hashed_password,
                "full_name": full_name,
                "is_active": True,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
        )
        db.commit()
        print(f"Admin user {email} created successfully!")
    except Exception as e:
        print(f"Error creating admin user: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Create admin user")
    parser.add_argument("--email", required=True, help="Admin email")
    parser.add_argument("--password", required=True, help="Admin password")
    parser.add_argument("--name", default="Admin User", help="Admin full name")
    args = parser.parse_args()
    
    create_admin(args.email, args.password, args.name)

