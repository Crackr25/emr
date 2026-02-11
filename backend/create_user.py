"""
Utility script to create users in the database.
Run this after initializing the database to create test users.

Usage:
    python create_user.py --email admin@example.com --password admin123 --role admin
"""
import asyncio
import sys
from pathlib import Path

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.database import AsyncSessionLocal
from app.models import User, UserRole
from app.auth import get_password_hash
from sqlalchemy import select


async def create_user(email: str, password: str, role: UserRole):
    """Create a new user in the database."""
    async with AsyncSessionLocal() as db:
        try:
            # Check if user already exists
            result = await db.execute(select(User).where(User.email == email))
            existing_user = result.scalar_one_or_none()
            
            if existing_user:
                print(f"✗ User with email '{email}' already exists.")
                return
            
            # Create new user
            hashed_password = get_password_hash(password)
            new_user = User(
                email=email,
                hashed_password=hashed_password,
                role=role,
                is_active=True
            )
            
            db.add(new_user)
            await db.commit()
            await db.refresh(new_user)
            
            print(f"✓ Successfully created user:")
            print(f"  ID: {new_user.id}")
            print(f"  Email: {new_user.email}")
            print(f"  Role: {new_user.role.value}")
            print(f"  Created at: {new_user.created_at}")
            
        except Exception as e:
            print(f"✗ Error creating user: {e}")
            await db.rollback()
            raise


async def list_users():
    """List all users in the database."""
    async with AsyncSessionLocal() as db:
        try:
            result = await db.execute(select(User))
            users = result.scalars().all()
            
            if not users:
                print("No users found in the database.")
                return
            
            print(f"\n{'ID':<5} {'Email':<30} {'Role':<10} {'Active':<8} {'Created At'}")
            print("-" * 80)
            
            for user in users:
                print(f"{user.id:<5} {user.email:<30} {user.role.value:<10} {str(user.is_active):<8} {user.created_at}")
            
            print(f"\nTotal users: {len(users)}")
            
        except Exception as e:
            print(f"✗ Error listing users: {e}")
            raise


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="User management script")
    parser.add_argument("--email", type=str, help="User email address")
    parser.add_argument("--password", type=str, help="User password")
    parser.add_argument(
        "--role",
        type=str,
        choices=["admin", "doctor", "nurse"],
        default="nurse",
        help="User role (default: nurse)"
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all users"
    )
    
    args = parser.parse_args()
    
    if args.list:
        asyncio.run(list_users())
    elif args.email and args.password:
        role = UserRole(args.role)
        asyncio.run(create_user(args.email, args.password, role))
    else:
        parser.print_help()
        print("\nExample usage:")
        print("  python create_user.py --email admin@emr.com --password admin123 --role admin")
        print("  python create_user.py --list")
