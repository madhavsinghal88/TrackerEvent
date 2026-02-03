from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, List, Dict
from datetime import datetime
from pydantic import BaseModel
from sqlalchemy.orm import Session
import logging

from database import get_db
from models import Event as DBEvent, UserEvent as DBUserEvent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="EventHub API",
    description="API for managing events",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class EventCreate(BaseModel):
    title: str
    date: str
    city: str
    location: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    registration_url: str
    source: Optional[str] = "SAP"

class UserEventCreate(BaseModel):
    event_id: int
    user_id: str

@app.get("/")
def read_root():
    return {"message": "EventHub API", "status": "running"}

@app.get("/api/events")
def get_events_api(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    search: str = "",
    city: str = "",
    start_date: str = "",
    end_date: str = "",
    db: Session = Depends(get_db),
):
    query = db.query(DBEvent)

    if search:
        s = f"%{search.lower()}%"
        query = query.filter(
            DBEvent.title.ilike(s)
            | DBEvent.description.ilike(s)
            | DBEvent.city.ilike(s)
        )

    if city:
        query = query.filter(DBEvent.city.ilike(f"%{city}%"))

    if start_date:
        try:
            start = datetime.fromisoformat(start_date)
            query = query.filter(DBEvent.date >= start)
        except ValueError:
            pass

    if end_date:
        try:
            end = datetime.fromisoformat(end_date)
            query = query.filter(DBEvent.date <= end)
        except ValueError:
            pass

    events = (
        query.order_by(DBEvent.date.asc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return events

@app.get("/api/events/{event_id}")
def get_event_api(event_id: int, db: Session = Depends(get_db)):
    event = db.query(DBEvent).filter(DBEvent.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event

@app.post("/api/events")
def create_event(event: EventCreate, db: Session = Depends(get_db)):
    try:
        event_date = datetime.fromisoformat(event.date)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format")

    db_event = DBEvent(
        title=event.title,
        date=event_date,
        city=event.city,
        location=event.location,
        description=event.description,
        image_url=event.image_url,
        registration_url=event.registration_url,
        source=event.source or "SAP",
    )
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event

@app.get("/api/cities")
def get_cities_api(db: Session = Depends(get_db)):
    cities = db.query(DBEvent.city).distinct().all()
    return sorted({c[0] for c in cities if c[0]})

@app.get("/api/stats")
def get_stats_api(db: Session = Depends(get_db)):
    now = datetime.utcnow()
    total_events = db.query(DBEvent).count()
    upcoming_events = db.query(DBEvent).filter(DBEvent.date > now).count()
    cities_count = db.query(DBEvent.city).distinct().count()
    return {
        "total_events": total_events,
        "upcoming_events": upcoming_events,
        "cities_count": cities_count,
    }

@app.post("/api/user-events")
def add_user_event_api(user_event: UserEventCreate, db: Session = Depends(get_db)):
    if not db.query(DBEvent).filter(DBEvent.id == user_event.event_id).first():
        raise HTTPException(status_code=404, detail="Event not found")

    existing = (
        db.query(DBUserEvent)
        .filter(
            DBUserEvent.user_id == user_event.user_id,
            DBUserEvent.event_id == user_event.event_id,
        )
        .first()
    )

    if existing:
        raise HTTPException(status_code=400, detail="Already in list")

    db_user_event = DBUserEvent(
        user_id=user_event.user_id,
        event_id=user_event.event_id,
    )
    db.add(db_user_event)
    db.commit()
    return {"message": "Event added"}

@app.get("/api/user-events/{user_id}")
def get_user_events_api(user_id: str, db: Session = Depends(get_db)):
    user_events = (
        db.query(DBUserEvent)
        .filter(DBUserEvent.user_id == user_id)
        .all()
    )
    event_ids = [ue.event_id for ue in user_events]
    if not event_ids:
        return []
    events = (
        db.query(DBEvent)
        .filter(DBEvent.id.in_(event_ids))
        .order_by(DBEvent.date.asc())
        .all()
    )
    return events

@app.delete("/api/user-events/{user_id}/{event_id}")
def remove_user_event_api(user_id: str, event_id: int, db: Session = Depends(get_db)):
    user_event = (
        db.query(DBUserEvent)
        .filter(
            DBUserEvent.user_id == user_id,
            DBUserEvent.event_id == event_id,
        )
        .first()
    )
    if not user_event:
        raise HTTPException(status_code=404, detail="Not found")

    db.delete(user_event)
    db.commit()
    return {"message": "Event removed"}

@app.get("/api/calendar/{user_id}")
def get_calendar_events(
    user_id: str,
    month: int = None,
    year: int = None,
    db: Session = Depends(get_db),
):
    user_events = (
        db.query(DBUserEvent)
        .filter(DBUserEvent.user_id == user_id)
        .all()
    )
    event_ids = [ue.event_id for ue in user_events]
    if not event_ids:
        return {}

    events = db.query(DBEvent).filter(DBEvent.id.in_(event_ids)).all()

    now = datetime.utcnow()
    month = month or now.month
    year = year or now.year
    
    calendar = {}
    for event in events:
        try:
            event_date = event.date
            if event_date.month == month and event_date.year == year:
                date_key = event_date.strftime("%Y-%m-%d")
                if date_key not in calendar:
                    calendar[date_key] = []
                calendar[date_key].append(event)
        except:
            pass
    
    return calendar

@app.post("/api/admin/scrape")
def trigger_scrape():
    try:
        from scraper import run_scraper
        run_scraper()
        return {"message": "Scraping completed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.on_event("startup")
def on_startup():
    from database import init_db
    from models import Event, UserEvent
    init_db()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)