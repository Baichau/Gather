from datetime import datetime, timezone, timedelta
from fastapi import FastAPI, Depends, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from .config import settings
from .db import Base, engine, get_db, SessionLocal
from .models import User, Event, Participation, Review, Report
from .schemas import EventCreate, EventOut, EventUpdate, ProfileUpdate, ReviewCreate
from .auth import current_user

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Gather API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in settings.cors_origins.split(",")],
                   allow_credentials=False, allow_methods=["*"], allow_headers=["*"])

def seed_demo_events():
    if settings.app_env != "development" or settings.allow_dev_auth is not True:
        return
    db = SessionLocal()
    try:
        if db.query(Event).count() > 0:
            return
        organizer = db.query(User).filter_by(telegram_id=settings.dev_telegram_user_id + 900000000).first()
        if not organizer:
            organizer = User(
                telegram_id=settings.dev_telegram_user_id + 900000000,
                first_name="Gather Host",
                username="gather_demo",
                language="en",
                city="Gomel",
            )
            db.add(organizer)
            db.flush()
        now = datetime.now(timezone.utc)
        demos = [
            ("Board Game Social", "Meet new people over cozy strategy and party games.", "games", 4, "Creative Hub", "Sovetskaya Street 24", 18),
            ("Gomel Sunday Hike", "An easy-paced lakeside hike with a coffee stop after.", "sports", 2, "Riverside Meeting Point", "Kirova Avenue", 24),
            ("English Conversation Club", "Friendly small-group practice for intermediate and advanced speakers.", "languages", 3, "Central Library", "Internatsionalnaya 6", 16),
            ("Photography Walk", "Explore architectural details and evening light around the old town.", "creative", 5, "Lenin Square", "Lenin Square", 20),
            ("Startup & Ideas Meetup", "Share projects, find collaborators and discuss practical business ideas.", "professional", 6, "Impact Space", "Lenina Avenue 10", 30),
        ]
        for index, (title, description, category, days, venue, address, capacity) in enumerate(demos):
            db.add(Event(
                organizer_id=organizer.id,
                title=title,
                description=description,
                category=category,
                starts_at=now + timedelta(days=days, hours=18 - index),
                venue_name=venue,
                address=address,
                city="Gomel",
                country="Belarus",
                capacity=capacity,
                status="published",
            ))
        db.commit()
    finally:
        db.close()

seed_demo_events()

def me(db: Session = Depends(get_db), authorization: str | None = Header(default=None)):
    return current_user(db, authorization)

@app.get("/health")
def health():
    return {"status": "ok", "service": "gather-api"}

@app.get("/api/v1/me")
def profile(user: User = Depends(me), db: Session = Depends(get_db)):
    hosted = db.query(Event).filter_by(organizer_id=user.id).count()
    attended = db.query(Participation).filter_by(user_id=user.id, attended=True).count()
    history = db.query(Participation).filter_by(user_id=user.id).order_by(Participation.joined_at.desc()).limit(50).all()
    return {"id": user.id, "first_name": user.first_name,
            "username": user.username, "language": user.language, "city": user.city,
            "hosted": hosted, "attended": attended,
            "participations": [{"event_id": p.event_id, "status": p.status,
                                "attended": p.attended, "joined_at": p.joined_at} for p in history]}

@app.patch("/api/v1/me")
def update_profile(payload: ProfileUpdate, user: User = Depends(me),
                  db: Session = Depends(get_db)):
    updates = payload.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(user, key, value)
    db.commit()
    db.refresh(user)
    return {"status": "profile_updated"}

@app.delete("/api/v1/me", status_code=204)
def delete_account(user: User = Depends(me), db: Session = Depends(get_db)):
    db.query(Participation).filter_by(user_id=user.id).delete(synchronize_session=False)
    db.query(Review).filter(Review.reviewer_id == user.id).delete(synchronize_session=False)
    db.query(Review).filter(Review.organizer_id == user.id).delete(synchronize_session=False)
    db.query(Report).filter_by(reporter_id=user.id).delete(synchronize_session=False)
    db.query(Event).filter_by(organizer_id=user.id).update({"status": "cancelled"},
                                                           synchronize_session=False)
    user.username = None
    user.first_name = "Deleted user"
    user.language = "ru"
    user.city = "Gomel"
    user.is_blocked = True
    db.commit()
    return None

@app.get("/api/v1/events", response_model=list[EventOut])
def list_events(city: str = Query(default="Gomel"), category: str | None = None,
                search: str | None = None,
                lat: float | None = None, lon: float | None = None, radius_km: float = 20,
                db: Session = Depends(get_db), user: User = Depends(me)):
    q = db.query(Event).filter(Event.status == "published", Event.city == city,
                               Event.starts_at >= datetime.now(timezone.utc))
    if category and category != "all":
        q = q.filter(Event.category == category)
    if search:
        term = f"%{search.strip()}%"
        q = q.filter(or_(Event.title.ilike(term), Event.description.ilike(term)))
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
    result = []
    for event in events:
        item = EventOut.model_validate(event)
        item.joined_count = db.query(Participation).filter_by(
            event_id=event.id, status="joined"
        ).count()
        result.append(item)
    return result

@app.get("/api/v1/events/{event_id}")
def event_detail(event_id: int, db: Session = Depends(get_db),
                 user: User = Depends(me)):
    event = db.query(Event).filter_by(id=event_id).first()
    if not event:
        raise HTTPException(404, "Event not found")
    organizer = db.query(User).filter_by(id=event.organizer_id).first()
    joined = db.query(Participation).filter_by(event_id=event.id, status="joined").count()
    waiting = db.query(Participation).filter_by(event_id=event.id, status="waiting").count()
    participation = db.query(Participation).filter_by(
        event_id=event.id, user_id=user.id
    ).first()
    reviews = db.query(Review).filter_by(organizer_id=event.organizer_id).all()
    average = round(sum(r.score for r in reviews) / len(reviews), 1) if reviews else None
    return {
        "id": event.id,
        "title": event.title,
        "description": event.description,
        "category": event.category,
        "starts_at": event.starts_at,
        "venue_name": event.venue_name,
        "address": event.address,
        "latitude": event.latitude,
        "longitude": event.longitude,
        "city": event.city,
        "country": event.country,
        "capacity": event.capacity,
        "is_recurring": event.is_recurring,
        "organizer_id": event.organizer_id,
        "status": event.status,
        "joined_count": joined,
        "waiting_count": waiting,
        "participation_status": participation.status if participation else None,
        "is_organizer": event.organizer_id == user.id,
        "organizer": {
            "first_name": organizer.first_name if organizer else "Organizer",
            "username": organizer.username if organizer else None,
        },
        "organizer_rating": average,
        "review_count": len(reviews),
    }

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

@app.patch("/api/v1/events/{event_id}", response_model=EventOut)
def update_event(event_id: int, payload: EventUpdate,
                 db: Session = Depends(get_db), user: User = Depends(me)):
    event = db.query(Event).filter_by(id=event_id).with_for_update().first()
    if not event:
        raise HTTPException(404, "Event not found")
    if event.organizer_id != user.id:
        raise HTTPException(403, "Only the organizer can edit this event")
    if event.status == "cancelled":
        raise HTTPException(409, "A cancelled event cannot be edited")
    updates = payload.model_dump(exclude_unset=True)
    if "starts_at" in updates and updates["starts_at"] <= datetime.now(timezone.utc):
        raise HTTPException(400, "Event must start in the future")
    if "capacity" in updates:
        joined_count = db.query(Participation).filter_by(event_id=event.id, status="joined").count()
        if updates["capacity"] < joined_count:
            raise HTTPException(409, "Capacity cannot be lower than the current attendee count")
    for key, value in updates.items():
        setattr(event, key, value)
    db.commit()
    db.refresh(event)
    return event

@app.post("/api/v1/events/{event_id}/cancel")
def cancel_event(event_id: int, db: Session = Depends(get_db), user: User = Depends(me)):
    event = db.query(Event).filter_by(id=event_id).with_for_update().first()
    if not event:
        raise HTTPException(404, "Event not found")
    if event.organizer_id != user.id:
        raise HTTPException(403, "Only the organizer can cancel this event")
    if event.status == "cancelled":
        return {"status": "already_cancelled"}
    event.status = "cancelled"
    db.commit()
    return {"status": "cancelled"}

@app.post("/api/v1/events/{event_id}/join")
def join_event(event_id: int, db: Session = Depends(get_db), user: User = Depends(me)):
    event = db.query(Event).filter_by(id=event_id, status="published").with_for_update().first()
    if not event: raise HTTPException(404, "Event not found")
    if event.organizer_id == user.id: raise HTTPException(400, "Organizers cannot join their own event")
    existing = db.query(Participation).filter_by(event_id=event.id, user_id=user.id).first()
    if existing and existing.status == "joined":
        return {"status": "already_joined"}
    if existing and existing.status == "waiting":
        return {"status": "already_waiting"}
    count = db.query(Participation).filter_by(event_id=event.id, status="joined").count()
    if count >= event.capacity:
        if existing:
            existing.status = "waiting"
            existing.attended = None
        else:
            db.add(Participation(event_id=event.id, user_id=user.id, status="waiting"))
        db.commit()
        return {"status": "waiting"}
    if existing:
        existing.status = "joined"
        existing.attended = None
    else:
        db.add(Participation(event_id=event.id, user_id=user.id, status="joined"))
    db.commit()
    return {"status": "joined", "chat": "Event topic access instructions will appear here when Telegram group is configured."}

@app.post("/api/v1/events/{event_id}/leave")
def leave_event(event_id: int, db: Session = Depends(get_db), user: User = Depends(me)):
    event = db.query(Event).filter_by(id=event_id).with_for_update().first()
    if not event:
        raise HTTPException(404, "Event not found")
    p = db.query(Participation).filter_by(event_id=event_id, user_id=user.id).first()
    if not p or p.status not in ("joined", "waiting"):
        raise HTTPException(404, "Active booking not found")
    was_joined = p.status == "joined"
    p.status = "left"
    p.attended = None
    if was_joined:
        next_waiter = db.query(Participation).filter_by(
            event_id=event_id, status="waiting"
        ).order_by(Participation.joined_at.asc()).first()
        if next_waiter:
            next_waiter.status = "joined"
    db.commit()
    return {"status": "left", "promoted_waiting_user": bool(was_joined)}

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
    if event.status == "cancelled":
        raise HTTPException(409, "Cancelled events cannot receive reviews")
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
    if not db.query(Event).filter_by(id=event_id).first():
        raise HTTPException(404, "Event not found")
    reason = reason.strip()
    if not reason or len(reason) > 80:
        raise HTTPException(400, "A valid report reason is required")
    report = Report(reporter_id=user.id, event_id=event_id, reason=reason[:80], details=details[:1000])
    db.add(report); db.commit()
    return {"status": "report_received"}
