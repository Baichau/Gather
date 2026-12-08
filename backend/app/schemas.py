from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict, field_validator

Category = Literal["sports", "languages", "games", "creative", "professional"]

def utc_datetime(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)

class EventCreate(BaseModel):
    title: str = Field(min_length=4, max_length=120)
    description: str = Field(default="", max_length=2000)
    category: Category
    starts_at: datetime
    venue_name: str = Field(min_length=2, max_length=160)
    address: str = Field(min_length=3, max_length=240)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    city: str = "Gomel"
    country: str = "Belarus"
    capacity: int = Field(default=10, ge=2, le=200)
    is_recurring: bool = False

    @field_validator("starts_at")
    @classmethod
    def normalize_starts_at(cls, value: datetime) -> datetime:
        return utc_datetime(value)

class EventUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=4, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    category: Category | None = None
    starts_at: datetime | None = None
    venue_name: str | None = Field(default=None, min_length=2, max_length=160)
    address: str | None = Field(default=None, min_length=3, max_length=240)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    capacity: int | None = Field(default=None, ge=2, le=200)

    @field_validator("starts_at")
    @classmethod
    def normalize_starts_at(cls, value: datetime | None) -> datetime | None:
        return utc_datetime(value) if value is not None else None

class ProfileUpdate(BaseModel):
    first_name: str | None = Field(default=None, min_length=1, max_length=128)
    username: str | None = Field(default=None, max_length=64)
    language: Literal["ru", "be", "en"] | None = None
    city: str | None = Field(default=None, min_length=1, max_length=100)

class ReviewCreate(BaseModel):
    score: int = Field(ge=1, le=5)
    comment: str = Field(default="", max_length=500)

class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    category: str
    starts_at: datetime
    venue_name: str
    address: str
    latitude: float | None
    longitude: float | None
    city: str
    country: str
    capacity: int
    is_recurring: bool
    organizer_id: int
    status: str
    joined_count: int = 0
