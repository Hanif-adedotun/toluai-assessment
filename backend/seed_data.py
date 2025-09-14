#!/usr/bin/env python3
"""
Seed script to create admin user and test rooms
"""
import asyncio
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import AsyncSessionLocal, engine, Base
from app.models import User, Room
from app.auth import UserManager


async def create_admin_user():
    """Create an admin user"""
    async with AsyncSessionLocal() as session:
        from app.auth import SQLAlchemyUserDatabase
        user_db = SQLAlchemyUserDatabase(session, User)
        user_manager = UserManager(user_db)
        
        # Check if admin already exists
        try:
            admin = await user_manager.get_by_email("admin@example.com")
            print(f"Admin user already exists: {admin.email}")
            return admin
        except:
            pass
        
        # Create admin user
        from app.schemas import UserCreate
        admin_data = UserCreate(email="admin@example.com", password="adminpass123")
        admin = await user_manager.create(admin_data, safe=False)
        
        # Make them admin
        admin.is_superuser = True
        admin.is_verified = True
        await session.commit()
        await session.refresh(admin)
        
        print(f"Created admin user: {admin.email}")
        return admin


async def create_test_rooms():
    """Create some test rooms"""
    async with AsyncSessionLocal() as session:
        # Check if rooms already exist
        result = await session.execute(select(Room))
        existing_rooms = result.scalars().all()
        
        if existing_rooms:
            print(f"Rooms already exist: {[r.name for r in existing_rooms]}")
            return existing_rooms
        
        # Create test rooms
        rooms_data = [
            {"name": "Conference Room A", "location": "Floor 1"},
            {"name": "Meeting Room B", "location": "Floor 2"},
            {"name": "Board Room", "location": "Floor 3"},
            {"name": "Small Meeting Room", "location": "Floor 1"},
        ]
        
        rooms = []
        for room_data in rooms_data:
            room = Room(**room_data)
            session.add(room)
            rooms.append(room)
        
        await session.commit()
        
        for room in rooms:
            await session.refresh(room)
            print(f"Created room: {room.name} at {room.location}")
        
        return rooms


async def main():
    """Main seed function"""
    print("Seeding database...")
    
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create admin user
    admin = await create_admin_user()
    
    # Create test rooms
    rooms = await create_test_rooms()
    
    print("Seeding completed!")


if __name__ == "__main__":
    asyncio.run(main())
