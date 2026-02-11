"""
Database initialization script.
Run this script to create all database tables.

Usage:
    python init_db.py
"""
import asyncio
import sys
from pathlib import Path

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.database import engine, Base
from app.models import User, UserRole  # Import all models here


async def init_db():
    """Initialize the database by creating all tables."""
    print("Starting database initialization...")
    
    try:
        async with engine.begin() as conn:
            # Drop all tables (use with caution in production!)
            # await conn.run_sync(Base.metadata.drop_all)
            # print("Dropped existing tables.")
            
            # Create all tables
            await conn.run_sync(Base.metadata.create_all)
            print("✓ Successfully created all database tables.")
            
    except Exception as e:
        print(f"✗ Error initializing database: {e}")
        raise
    finally:
        await engine.dispose()
        print("Database connection closed.")


async def drop_db():
    """Drop all database tables. USE WITH CAUTION!"""
    print("WARNING: Dropping all database tables...")
    
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
            print("✓ Successfully dropped all database tables.")
    except Exception as e:
        print(f"✗ Error dropping database: {e}")
        raise
    finally:
        await engine.dispose()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Database initialization script")
    parser.add_argument(
        "--drop",
        action="store_true",
        help="Drop all tables before creating (WARNING: deletes all data)"
    )
    
    args = parser.parse_args()
    
    if args.drop:
        response = input("Are you sure you want to DROP all tables? This will delete all data. (yes/no): ")
        if response.lower() == "yes":
            asyncio.run(drop_db())
            asyncio.run(init_db())
        else:
            print("Operation cancelled.")
    else:
        asyncio.run(init_db())
