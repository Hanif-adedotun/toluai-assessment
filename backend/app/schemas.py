from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from fastapi_users import schemas as fu_schemas
from pydantic import BaseModel, Field


class UserRead(fu_schemas.BaseUser[uuid.UUID]):
    full_name: Optional[str] = None


class UserCreate(fu_schemas.BaseUserCreate):
    full_name: Optional[str] = None


class UserUpdate(fu_schemas.BaseUserUpdate):
    full_name: Optional[str] = None


class RoomCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    location: Optional[str] = None


class RoomRead(BaseModel):
    id: int
    name: str
    location: Optional[str] = None

    class Config:
        from_attributes = True


class BookingCreate(BaseModel):
    room_id: int
    start_time: datetime
    end_time: datetime


class BookingRead(BaseModel):
    id: int
    user_id: uuid.UUID
    room_id: int
    start_time: datetime
    end_time: datetime

    class Config:
        from_attributes = True


