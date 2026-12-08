import os

os.environ["DATABASE_URL"] = "sqlite+pysqlite:///:memory:"
os.environ["APP_ENV"] = "development"
os.environ["ALLOW_DEV_AUTH"] = "true"

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, get_db
from app.main import app, me
from app.models import Event, Participation, User


engine = create_engine(
    "sqlite+pysqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base.metadata.create_all(bind=engine)


def override_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


organizer = None
attendee = None


def override_organizer(db):
    session = db
    user = session.query(User).filter_by(telegram_id=111).first()
    if not user:
        user = User(telegram_id=111, first_name="Organizer")
        session.add(user)
        session.commit()
        session.refresh(user)
    return user


def override_attendee(db):
    user = db.query(User).filter_by(telegram_id=222).first()
    if not user:
        user = User(telegram_id=222, first_name="Attendee")
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


app.dependency_overrides[get_db] = override_db


def test_organizer_cannot_join_and_waitlist_capacity():
    with TestingSession() as db:
        db.query(Participation).delete()
        db.query(Event).delete()
        db.query(User).delete()

        organizer_user = User(telegram_id=111, first_name="Organizer")
        attendee_user = User(telegram_id=222, first_name="Attendee")
        db.add_all([organizer_user, attendee_user])
        db.commit()
        db.refresh(organizer_user)
        db.refresh(attendee_user)

        event = Event(
            organizer_id=organizer_user.id,
            title="Board games",
            description="Meetup",
            category="games",
            starts_at=__import__("datetime").datetime.now(__import__("datetime").timezone.utc) + __import__("datetime").timedelta(days=2),
            venue_name="Club",
            address="Central",
            city="Gomel",
            country="Belarus",
            capacity=1,
            status="published",
        )
        db.add(event)
        db.commit()
        db.refresh(event)
        event_id = event.id

    app.dependency_overrides[me] = lambda: override_organizer(TestingSession())
    client = TestClient(app)
    response = client.post(f"/api/v1/events/{event_id}/join")
    assert response.status_code == 400

    app.dependency_overrides[me] = lambda: override_attendee(TestingSession())
    client = TestClient(app)
    first = client.post(f"/api/v1/events/{event_id}/join")
    assert first.status_code == 200
    assert first.json()["status"] == "joined"

    second_session = TestingSession()
    second_user = User(telegram_id=333, first_name="Second attendee")
    second_session.add(second_user)
    second_session.commit()
    second_session.refresh(second_user)
    second_id = second_user.id
    second_session.close()

    app.dependency_overrides[me] = lambda: User(
        id=second_id, telegram_id=333, first_name="Second attendee"
    )
    waiting = client.post(f"/api/v1/events/{event_id}/join")
    assert waiting.status_code == 200
    assert waiting.json()["status"] == "waiting"


def test_cancel_is_organizer_only():
    with TestingSession() as db:
        event = db.query(Event).first()
        if not event:
            organizer_user = User(telegram_id=444, first_name="Owner")
            db.add(organizer_user)
            db.commit()
            db.refresh(organizer_user)
            event = Event(
                organizer_id=organizer_user.id,
                title="Canceled meetup",
                description="",
                category="sports",
                starts_at=__import__("datetime").datetime.now(__import__("datetime").timezone.utc),
                venue_name="Park",
                address="Park road",
                city="Gomel",
                country="Belarus",
                capacity=10,
            )
            db.add(event)
            db.commit()
            db.refresh(event)

        event_id = event.id
        organizer_id = event.organizer_id

    app.dependency_overrides[me] = lambda: TestingSession().query(User).filter_by(id=organizer_id).first()
    response = TestClient(app).post(f"/api/v1/events/{event_id}/cancel")
    assert response.status_code == 200


def test_search_and_event_detail():
    with TestingSession() as db:
        organizer = db.query(User).filter_by(telegram_id=555).first()
        if not organizer:
            organizer = User(telegram_id=555, first_name="Search Organizer")
            db.add(organizer)
            db.commit()
            db.refresh(organizer)
        event = Event(
            organizer_id=organizer.id,
            title="Coffee and conversation",
            description="A friendly morning meetup",
            category="languages",
            starts_at=__import__("datetime").datetime.now(__import__("datetime").timezone.utc) + __import__("datetime").timedelta(days=2),
            venue_name="Central Cafe",
            address="Central Street 1",
            city="Gomel",
            country="Belarus",
            capacity=12,
            status="published",
        )
        db.add(event)
        db.commit()
        db.refresh(event)
        event_id = event.id

    app.dependency_overrides[me] = lambda: override_attendee(TestingSession())
    client = TestClient(app)

    search_response = client.get("/api/v1/events", params={"city": "Gomel", "search": "coffee"})
    assert search_response.status_code == 200
    assert any(item["title"] == "Coffee and conversation" for item in search_response.json())

    detail_response = client.get(f"/api/v1/events/{event_id}")
    assert detail_response.status_code == 200
    assert detail_response.json()["venue_name"] == "Central Cafe"
