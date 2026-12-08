from datetime import datetime, timezone
from fastapi import FastAPI, Depends, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from .config import settings
from .db import Base, engine, get_db
from .models import User, Event, Participation, Review, Report
from .schemas import EventCreate, EventOut, ReviewCreate
from .auth import current_user

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Gather API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in settings.cors_origins.split(",")],
                   allow_credentials=False, allow_methods=["*"], allow_headers=["*"])

def me(db: Session = Depends(get_db), authorization: str | None = Header(default=None)):
    return current_user(db, authorization)

@app.get("/health")
def health():
    return {"status": "ok", "service": "gather-api"}

@app.get("/api/v1/me")
def profile(user: User = Depends(me), db: Session = Depends(get_db)):
    hosted = db.query(Event).filter_by(organizer_id=user.id).count()
    attended = db.query(Participation).filter_by(user_id=user.id, attended=True).count()
    return {"id": user.id, "first_name": user.first_name, "username": user.username,
            "language": user.language, "city": user.city, "hosted": hosted, "attended": attended}

@app.get("/api/v1/events", response_model=list[EventOut])
def list_events(city: str = Query(default="Gomel"), category: str | None = None,
                lat: float | None = None, lon: float | None = None, radius_km: float = 20,
                db: Session = Depends(get_db), user: User = Depends(me)):
    q = db.query(Event).filter(Event.status == "published", Event.city == city,
                               Event.starts_at >= datetime.now(timezone.utc))
    if category and category != "all":
        q = q.filter(Event.category == category)
    events = q.order_by(Event.starts_at.asc()).limit(100).all()
    # Radius filtering is performed only when the event and user coordinates exist.
    # PostGIS spatial index can replace this Haversine pass as the dataset grows.
    if lat is not None and lon is not None:
        import math
        def distance(e):
            if e.latitude is None or e.longitude is None: return float("inf")
            p1, p2 = math.radians(lat), math.radians(e.latitude)
            dp, dl = p2-p1, math.radians(e.longitude-lon)
            a = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
            return 6371 * 2 * math.asin(math.sqrt(a))
        events = [e for e in events if distance(e) <= min(max(radius_km, 1), 100)]
        events.sort(key=distance)
    return events

@app.post("/api/v1/events", response_model=EventOut, status_code=201)
def create_event(payload: EventCreate, db: Session = Depends(get_db), user: User = Depends(me)):
    if payload.starts_at <= datetime.now(timezone.utc):
        raise HTTPException(400, "Event must start in the future")
    if payload.latitude is None or payload.longitude is None:
        # Manual address is permitted; precise coordinates are optional.
        pass
    event = Event(**payload.model_dump(), organizer_id=user.id)
    db.add(event); db.commit(); db.refresh(event)
    return event

@app.post("/api/v1/events/{event_id}/join")
def join_event(event_id: int, db: Session = Depends(get_db), user: User = Depends(me)):
    event = db.query(Event).filter_by(id=event_id, status="published").with_for_update().first()
    if not event: raise HTTPException(404, "Event not found")
    if event.organizer_id == user.id: raise HTTPException(400, "Organizers cannot join their own event")
    existing = db.query(Participation).filter_by(event_id=event.id, user_id=user.id).first()
    if existing and existing.status == "joined": return {"status": "already_joined"}
    count = db.query(Participation).filter_by(event_id=event.id, status="joined").count()
    if count >= event.capacity: raise HTTPException(409, "Event is full")
    if existing: existing.status = "joined"; existing.attended = None
    else: db.add(Participation(event_id=event.id, user_id=user.id))
    db.commit()
    return {"status": "joined", "chat": "Event topic access instructions will appear here when Telegram group is configured."}

@app.post("/api/v1/events/{event_id}/leave")
def leave_event(event_id: int, db: Session = Depends(get_db), user: User = Depends(me)):
    p = db.query(Participation).filter_by(event_id=event_id, user_id=user.id, status="joined").first()
    if not p: raise HTTPException(404, "Active booking not found")
    p.status = "left"; db.commit()
    return {"status": "left"}

@app.post("/api/v1/events/{event_id}/attendance/{telegram_user_id}")
def mark_attendance(event_id: int, telegram_user_id: int, attended: bool,
                    db: Session = Depends(get_db), user: User = Depends(me)):
    event = db.query(Event).filter_by(id=event_id).first()
    if not event: raise HTTPException(404, "Event not found")
    if event.organizer_id != user.id: raise HTTPException(403, "Only the organizer can confirm attendance")
    attendee = db.query(User).filter_by(telegram_id=telegram_user_id).first()
    if not attendee: raise HTTPException(404, "Attendee not found")
    p = db.query(Participation).filter_by(event_id=event_id, user_id=attendee.id).first()
    if not p or p.status != "joined": raise HTTPException(400, "No active booking")
    if event.starts_at > datetime.now(timezone.utc): raise HTTPException(400, "Attendance can only be marked after the event")
    p.attended = attended; p.status = "attended" if attended else "no_show"
    db.commit()
    return {"status": p.status}

@app.post("/api/v1/events/{event_id}/review")
def review_organizer(event_id: int, payload: ReviewCreate, db: Session = Depends(get_db), user: User = Depends(me)):
    event = db.query(Event).filter_by(id=event_id).first()
    if not event: raise HTTPException(404, "Event not found")
    if event.organizer_id == user.id: raise HTTPException(400, "You cannot review yourself")
    p = db.query(Participation).filter_by(event_id=event_id, user_id=user.id, attended=True).first()
    if not p: raise HTTPException(403, "Only confirmed attendees can review")
    if event.starts_at > datetime.now(timezone.utc): raise HTTPException(400, "Reviews open after the event")
    if db.query(Review).filter_by(event_id=event_id, reviewer_id=user.id).first():
        raise HTTPException(409, "You have already reviewed this event")
    db.add(Review(event_id=event_id, reviewer_id=user.id, organizer_id=event.organizer_id,
                  score=payload.score, comment=payload.comment))
    db.commit()
    return {"status": "review_saved"}

@app.post("/api/v1/reports")
def report_event(event_id: int, reason: str, details: str = "",
                 db: Session = Depends(get_db), user: User = Depends(me)):
    report = Report(reporter_id=user.id, event_id=event_id, reason=reason[:80], details=details[:1000])
    db.add(report); db.commit()
    return {"status": "report_received"}
