import json
import os
from datetime import datetime
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, asdict, field
from pathlib import Path

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
EVENTS_FILE = DATA_DIR / "events.json"
USER_EVENTS_FILE = DATA_DIR / "user_events.json"

@dataclass
class Event:
    id: int
    title: str
    date: str
    city: str
    location: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    registration_url: str = ""
    source: str = "SAP"
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

def load_json(file_path: Path) -> Dict[str, Any]:
    if not file_path.exists():
        return {}
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except:
        return {}

def save_json(file_path: Path, data: Dict[str, Any]):
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=2)

def get_events() -> List[Event]:
    data = load_json(EVENTS_FILE)
    return [Event(**v) for v in data.get("events", {}).values()]

def save_event(event: Event) -> Event:
    data = load_json(EVENTS_FILE)
    if "events" not in data:
        data["events"] = {}
    data["events"][str(event.id)] = asdict(event)
    save_json(EVENTS_FILE, data)
    return event

def get_event(event_id: int) -> Optional[Event]:
    events = get_events()
    return next((e for e in events if e.id == event_id), None)

def delete_event(event_id: int) -> bool:
    data = load_json(EVENTS_FILE)
    if "events" in data and str(event_id) in data["events"]:
        del data["events"][str(event_id)]
        save_json(EVENTS_FILE, data)
        return True
    return False

def get_user_events(user_id: str) -> List[Event]:
    data = load_json(USER_EVENTS_FILE)
    event_ids = data.get(user_id, [])
    events = get_events()
    return [e for e in events if str(e.id) in event_ids]

def add_user_event(user_id: str, event_id: int) -> bool:
    data = load_json(USER_EVENTS_FILE)
    if user_id not in data:
        data[user_id] = []
    event_id_str = str(event_id)
    if event_id_str not in data[user_id]:
        data[user_id].append(event_id_str)
        save_json(USER_EVENTS_FILE, data)
        return True
    return False

def remove_user_event(user_id: str, event_id: int) -> bool:
    data = load_json(USER_EVENTS_FILE)
    if user_id in data:
        event_id_str = str(event_id)
        if event_id_str in data[user_id]:
            data[user_id].remove(event_id_str)
            save_json(USER_EVENTS_FILE, data)
            return True
    return False

def is_event_in_user_list(user_id: str, event_id: int) -> bool:
    user_events = get_user_events(user_id)
    return any(e.id == event_id for e in user_events)

def get_cities() -> List[str]:
    events = get_events()
    cities = list(set(e.city for e in events if e.city))
    return sorted(cities)

def get_stats() -> Dict[str, int]:
    events = get_events()
    now = datetime.utcnow()
    upcoming = [e for e in events if datetime.fromisoformat(e.date.replace('Z', '+00:00')) > now]
    return {
        "total_events": len(events),
        "upcoming_events": len(upcoming),
        "cities_count": len(get_cities())
    }

def search_events(search: str = "", city: str = "", start_date: str = "", end_date: str = "") -> List[Event]:
    events = get_events()
    
    if search:
        search_lower = search.lower()
        events = [e for e in events if search_lower in e.title.lower() or 
                  (e.description and search_lower in e.description.lower()) or
                  search_lower in e.city.lower()]
    
    if city:
        events = [e for e in events if city.lower() in e.city.lower()]
    
    if start_date:
        start = datetime.fromisoformat(start_date)
        events = [e for e in events if datetime.fromisoformat(e.date.replace('Z', '+00:00')) >= start]
    
    if end_date:
        end = datetime.fromisoformat(end_date)
        events = [e for e in events if datetime.fromisoformat(e.date.replace('Z', '+00:0₀')) <= end]
    
    return sorted(events, key=lambda e: e.date)

def get_next_event_id() -> int:
    events = get_events()
    if not events:
        return 1
    return max(e.id for e in events) + 1