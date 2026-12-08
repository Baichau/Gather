from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

class EventCreate(BaseModel):
    title: str = Field(min_length=4, max_length=120)
    description: str = Field(default="", max_length=2000)
    category: str
    starts_at: datetime
    venue_name: str = Field(min_length=2, max_length=160)
    address: str = Field(min_length=3, max_length=240)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    city: str = "Gomel"
    country: str = "Belarus"
    capacity: int = Field(default=10, ge=2, le=200)
    is_recurring: bool = False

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
