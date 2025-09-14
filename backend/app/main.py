from __future__ import annotations

import asyncio
from datetime import datetime, timedelta
from typing import List

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from .auth import (
    current_active_user,
    current_superuser,
    get_auth_router,
    get_register_router,
    get_users_router,
    auth_backend,
)
from .db import Base, engine, get_async_session
from .models import User, Room, Booking
from .schemas import UserCreate, UserRead, UserUpdate, RoomCreate, RoomRead, BookingCreate, BookingRead

app = FastAPI(title="Meeting Room Booking - Backend")


@app.on_event("startup")
async def on_startup() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


# CORS for frontend during development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/test-public")
async def test_public():
    """Test public endpoint"""
    return {"message": "This is public"}


# Public room listing (for booking) - must be before auth routes
@app.get("/rooms/public", response_model=List[RoomRead])
async def get_public_rooms(
    session: AsyncSession = Depends(get_async_session),
):
    """Get all rooms (public endpoint for booking)"""
    result = await session.execute(select(Room))
    rooms = result.scalars().all()
    return rooms


# Auth routes
app.include_router(get_register_router(UserRead, UserCreate), prefix="/auth", tags=["auth"])
app.include_router(get_auth_router(auth_backend), prefix="/auth/jwt", tags=["auth"])
app.include_router(get_users_router(UserRead, UserUpdate), prefix="/users", tags=["users"])


# Room management endpoints (Admin only)
@app.get("/rooms", response_model=List[RoomRead])
async def get_rooms(
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_active_user),
):
    """Get all rooms (admin only)"""
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    result = await session.execute(select(Room))
    rooms = result.scalars().all()
    return rooms


@app.post("/rooms", response_model=RoomRead)
async def create_room(
    room_data: RoomCreate,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_superuser),
):
    """Create a new room (admin only)"""
    room = Room(name=room_data.name, location=room_data.location)
    session.add(room)
    await session.commit()
    await session.refresh(room)
    return room


@app.get("/rooms/{room_id}", response_model=RoomRead)
async def get_room(
    room_id: int,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_active_user),
):
    """Get a specific room"""
    result = await session.execute(select(Room).where(Room.id == room_id))
    room = result.scalar_one_or_none()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return room


# Booking endpoints
@app.get("/bookings", response_model=List[BookingRead])
async def get_user_bookings(
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_active_user),
):
    """Get current user's bookings"""
    result = await session.execute(
        select(Booking).where(Booking.user_id == current_user.id)
    )
    bookings = result.scalars().all()
    return bookings


@app.get("/bookings/all", response_model=List[BookingRead])
async def get_all_bookings(
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_superuser),
):
    """Get all bookings (admin only)"""
    result = await session.execute(select(Booking))
    bookings = result.scalars().all()
    return bookings


@app.post("/bookings", response_model=BookingRead)
async def create_booking(
    booking_data: BookingCreate,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_active_user),
):
    """Create a new booking"""
    # Validate booking duration (max 4 hours)
    duration = booking_data.end_time - booking_data.start_time
    if duration > timedelta(hours=4):
        raise HTTPException(status_code=400, detail="Booking cannot exceed 4 hours")
    
    if booking_data.start_time >= booking_data.end_time:
        raise HTTPException(status_code=400, detail="Start time must be before end time")
    
    # Check for overlapping bookings
    overlapping = await session.execute(
        select(Booking).where(
            and_(
                Booking.room_id == booking_data.room_id,
                Booking.start_time < booking_data.end_time,
                Booking.end_time > booking_data.start_time
            )
        )
    )
    if overlapping.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Room is already booked for this time")
    
    # Verify room exists
    room_result = await session.execute(select(Room).where(Room.id == booking_data.room_id))
    if not room_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Room not found")
    
    booking = Booking(
        user_id=current_user.id,
        room_id=booking_data.room_id,
        start_time=booking_data.start_time,
        end_time=booking_data.end_time
    )
    session.add(booking)
    await session.commit()
    await session.refresh(booking)
    return booking


@app.delete("/bookings/{booking_id}")
async def cancel_booking(
    booking_id: int,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_active_user),
):
    """Cancel a booking (user can cancel own, admin can cancel any)"""
    result = await session.execute(select(Booking).where(Booking.id == booking_id))
    booking = result.scalar_one_or_none()
    
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    # Check permissions
    if not current_user.is_superuser and booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Can only cancel your own bookings")
    
    await session.delete(booking)
    await session.commit()
    return {"message": "Booking cancelled"}


@app.get("/rooms/{room_id}/availability")
async def get_room_availability(
    room_id: int,
    date: str,  # YYYY-MM-DD format
    session: AsyncSession = Depends(get_async_session),
):
    """Get room availability for a specific date"""
    try:
        target_date = datetime.fromisoformat(date).date()
        start_of_day = datetime.combine(target_date, datetime.min.time())
        end_of_day = datetime.combine(target_date, datetime.max.time())
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    
    # Get all bookings for this room on this date
    result = await session.execute(
        select(Booking).where(
            and_(
                Booking.room_id == room_id,
                Booking.start_time >= start_of_day,
                Booking.end_time <= end_of_day
            )
        )
    )
    bookings = result.scalars().all()
    
    # Convert to time slots
    booked_slots = []
    for booking in bookings:
        booked_slots.append({
            "start_time": booking.start_time.isoformat(),
            "end_time": booking.end_time.isoformat()
        })
    
    return {
        "room_id": room_id,
        "date": date,
        "booked_slots": booked_slots
    }


