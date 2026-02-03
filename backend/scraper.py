import os
import re
import json
import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

import requests
from bs4 import BeautifulSoup
from sqlalchemy.orm import Session
from models import Event

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SAP_EVENTS_API_URL = os.getenv("SAP_EVENTS_API_URL")

class SAPEventScraper:
    def __init__(self):
        self.base_url = "https://www.sap.com/india/events/finder.html"
        self.api_url = SAP_EVENTS_API_URL
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        })
    
    def parse_date(self, date_string):
        try:
            date_string = date_string.strip()
            formats = [
                '%b %d, %Y, %I:%M:%S %p',  # "Feb 3, 2026, 12:00:00 AM"
                '%B %d, %Y, %I:%M:%S %p',  # "February 3, 2026, 12:00:00 AM"
                '%b %d, %Y',  # "Feb 3, 2026"
                '%B %d, %Y',  # "February 3, 2026"
                '%d %B %Y',  # "3 February 2026"
                '%B %d %Y',  # "February 3 2026"
                '%Y-%m-%d',
                '%Y-%m-%dT%H:%M:%S',
                '%d-%m-%Y',
            ]
            for fmt in formats:
                try:
                    return datetime.strptime(date_string, fmt)
                except ValueError:
                    continue
            return None
        except Exception as e:
            logger.error(f"Error parsing date: {e}")
            return None
    
    def extract_city(self, location):
        if not location:
            return "Unknown"
        city = location.strip()
        if ',' in city:
            city = city.split(',')[0].strip()
        return city
    
    def extract_event_details(self, event_card):
        try:
            title_elem = event_card.find('h3') or event_card.find('h2') or event_card.find(class_=re.compile(r'title|name', re.I))
            title = title_elem.get_text(strip=True) if title_elem else "SAP Event"
            
            date_elem = event_card.find(class_=re.compile(r'date|time', re.I)) or event_card.find('time')
            date_str = date_elem.get_text(strip=True) if date_elem else ""
            event_date = self.parse_date(date_str)
            
            location_elem = event_card.find(class_=re.compile(r'location|city|place', re.I))
            location = location_elem.get_text(strip=True) if location_elem else ""
            city = self.extract_city(location)
            
            desc_elem = event_card.find(class_=re.compile(r'desc|summary|excerpt', re.I)) or event_card.find('p')
            description = desc_elem.get_text(strip=True)[:500] if desc_elem else ""
            
            reg_elem = event_card.find('a', href=re.compile(r'regist|register|sign', re.I)) or event_card.find('a', class_=re.compile(r'btn|button|link', re.I))
            registration_url = reg_elem.get('href') if reg_elem else self.base_url
            if registration_url and not registration_url.startswith('http'):
                registration_url = f"https://www.sap.com{registration_url}"
            
            img_elem = event_card.find('img')
            image_url = img_elem.get('src') or img_elem.get('data-src') if img_elem else None
            
            return {
                'title': title,
                'date': event_date or datetime.utcnow(),
                'city': city,
                'location': location,
                'description': description,
                'image_url': image_url,
                'registration_url': registration_url or self.base_url,
                'source': 'SAP'
            }
        except Exception as e:
            logger.error(f"Error extracting event details: {e}")
            return None
    
    def _parse_event_from_json(self, item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Try to map a generic JSON event item from SAP's internal APIs
        into our unified event dict. This is defensive and tries several
        possible field names so it can work even if the JSON schema is
        slightly different across locales.
        """
        if not isinstance(item, dict):
            return None

        # Title
        title = item.get("title") or item.get("eventTitle") or item.get("name")
        if not title:
            return None

        # Date fields: try ISO date or human-readable date text
        raw_date = (
            item.get("startDate")
            or item.get("date")
            or item.get("dateText")
            or item.get("eventDate")
        )
        event_date = None
        if isinstance(raw_date, str):
            # Try ISO first
            try:
                event_date = datetime.fromisoformat(raw_date.replace("Z", "+00:00"))
            except Exception:
                event_date = self.parse_date(raw_date)

        # Location / city
        location = (
            item.get("locationText")
            or item.get("location")
            or item.get("place")
            or ""
        )
        city = self.extract_city(location)

        # Description
        description = (
            item.get("description")
            or item.get("summary")
            or item.get("teaserText")
            or ""
        )

        # Registration / details URL
        registration_url = (
            item.get("registrationUrl")
            or item.get("eventDetailsLink")
            or item.get("url")
            or self.base_url
        )
        if registration_url and not str(registration_url).startswith("http"):
            registration_url = f"https://www.sap.com{registration_url}"

        # Image
        image_url = (
            item.get("imageUrl")
            or item.get("image")
            or item.get("thumbnailUrl")
        )

        return {
            "title": str(title),
            "date": event_date or datetime.utcnow(),
            "city": city,
            "location": location,
            "description": str(description)[:500] if description else "",
            "image_url": image_url,
            "registration_url": registration_url or self.base_url,
            "source": "SAP",
        }

    def _extract_events_from_json_tree(self, data: Any) -> List[Dict[str, Any]]:
        """
        Recursively walk an arbitrary JSON structure and collect any
        objects that look like events (have a title and date-like info).
        This allows us to work with SAP's internal finder JSON without
        hard-coding the exact schema.
        """
        events: List[Dict[str, Any]] = []
        stack = [data]

        while stack:
            node = stack.pop()
            if isinstance(node, dict):
                candidate = self._parse_event_from_json(node)
                if candidate:
                    events.append(candidate)
                # Continue walking nested values
                for v in node.values():
                    stack.append(v)
            elif isinstance(node, list):
                for v in node:
                    stack.append(v)

        return events

    def scrape_events_from_solrsearch(self) -> List[Dict[str, Any]]:
        """
        Scrape events using SAP's solrsearch API endpoint.
        This is the actual endpoint that returns the event list.
        """
        try:
            url = "https://www.sap.com/bin/sapdx/solrsearch"
            
            params = {
                "showEventInfo": "true",
                "isResourceCenter": "true",
                "originalPath": "/content/sapdx/countries/en_in/events/finder",
                "targetPath": "/content/sapdx/languages/en_gb/events/finder",
                "pageLocale": "en_in",
                "json": json.dumps({
                    # Use in-person events component path (item_1585212917036)
                    # This filters to only in-person events at the API level
                    "componentPath": "/content/sapdx/languages/en_gb/events/finder/jcr:content/par/section_copy/section-par/resourcecenterdynamic/items/item_1585212917036",
                    "search": [],
                    "pagePath": "/content/sapdx/languages/en_gb/events/finder",
                    "page": 1,
                    "pageCount": 100,  # Increase to get more in-person events
                    "sortName": "startDate",
                    "sortType": "asc",
                    "isMultiselectSearch": False
                })
            }
            
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Referer": "https://www.sap.com/india/events/finder.html",
                "Accept": "application/json",
            }
            
            logger.info(f"Scraping events from solrsearch API: {url}")
            response = self.session.get(url, headers=headers, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            events: List[Dict[str, Any]] = []
            results = data.get("results", [])
            
            # Debug: log first event structure if available
            if results and logger.level <= logging.DEBUG:
                logger.debug(f"Sample event keys: {list(results[0].keys())}")
            
            for event_item in results:
                title = event_item.get("title")
                if not title:
                    continue
                
                # Filter: Only include in-person events
                # Check eventTypeInfo to determine if it's in-person
                event_type_info = event_item.get("eventTypeInfo", {})
                event_type = ""
                if isinstance(event_type_info, dict):
                    event_type = event_type_info.get("type", "") or event_type_info.get("eventType", "")
                
                # Skip virtual/online events
                title_lower = str(title).lower()
                registration_url = event_item.get("publicUrl") or event_item.get("basicUrl") or ""
                registration_lower = registration_url.lower()
                
                # Skip if it's clearly a virtual/online event
                is_virtual = (
                    "virtual" in title_lower
                    or "online" in title_lower
                    or "webinar" in title_lower
                    or "webcast" in title_lower
                    or "online" in registration_lower
                    or event_type in ["Virtual", "Virtual - Live", "Virtual - On-demand"]
                )
                
                if is_virtual:
                    continue  # Skip this event, only keep in-person
                
                # Parse startDate - SAP API returns format like "Feb 3, 2026, 12:00:00 AM"
                start_date = event_item.get("startDate")
                event_date = None
                if start_date:
                    if isinstance(start_date, (int, float)):
                        # Unix timestamp (milliseconds)
                        event_date = datetime.fromtimestamp(start_date / 1000)
                    elif isinstance(start_date, str):
                        # Try parsing SAP date format: "Feb 3, 2026, 12:00:00 AM"
                        try:
                            # Try common formats
                            formats = [
                                "%b %d, %Y, %I:%M:%S %p",  # "Feb 3, 2026, 12:00:00 AM"
                                "%B %d, %Y, %I:%M:%S %p",  # "February 3, 2026, 12:00:00 AM"
                                "%b %d, %Y",  # "Feb 3, 2026"
                                "%B %d, %Y",  # "February 3, 2026"
                                "%Y-%m-%d",
                                "%Y-%m-%dT%H:%M:%S",
                            ]
                            for fmt in formats:
                                try:
                                    event_date = datetime.strptime(start_date, fmt)
                                    break
                                except ValueError:
                                    continue
                            if not event_date:
                                # Try ISO format as fallback
                                event_date = datetime.fromisoformat(start_date.replace("Z", "+00:00"))
                        except:
                            event_date = self.parse_date(start_date)
                
                # Location - SAP API doesn't provide location in the list response
                # Check eventTypeInfo and also infer from URL/description
                location = ""
                event_type_info = event_item.get("eventTypeInfo", {})
                if isinstance(event_type_info, dict):
                    location = event_type_info.get("location") or event_type_info.get("venue") or ""
                
                # Check registration URL for location hints
                registration_url = event_item.get("publicUrl") or event_item.get("basicUrl") or ""
                if registration_url:
                    # URLs like "//www.sap.com/germany/events/..." contain country info
                    if "/germany/" in registration_url:
                        location = "Germany"
                    elif "/india/" in registration_url:
                        location = "India"
                    elif "/events/" in registration_url and "online" in registration_url.lower():
                        location = "Online"
                
                # City extraction
                city = self.extract_city(location)
                if not city and location:
                    city = location.split(",")[0].strip() if "," in location else location.strip()
                
                # Infer from event type and title
                if not city:
                    event_type = event_type_info.get("type", "") if isinstance(event_type_info, dict) else ""
                    title_lower = str(title).lower()
                    registration_lower = registration_url.lower()
                    
                    # Check if it's an online/virtual event
                    if any(keyword in title_lower for keyword in ["online", "virtual", "webinar", "webcast"]):
                        city = "Online"
                        location = "Online"
                    elif "online" in registration_lower:
                        city = "Online"
                        location = "Online"
                    elif event_type == "Virtual" or event_type == "Virtual - Live":
                        city = "Online"
                        location = "Online"
                    # Try to extract country from URL
                    elif "/germany/" in registration_url:
                        city = "Germany"
                        location = "Germany"
                    elif "/india/" in registration_url:
                        city = "India"
                        location = "India"
                    else:
                        city = "TBD"  # To Be Determined - better than "Unknown"
                
                # Description
                description = (
                    event_item.get("description")
                    or event_item.get("paragraph")
                    or event_item.get("summary")
                    or event_item.get("teaserText")
                    or ""
                )
                
                # Registration URL - use publicUrl from SAP API
                registration_url = event_item.get("publicUrl") or event_item.get("basicUrl") or ""
                
                # Build full URL - publicUrl is like "//www.sap.com/events/..."
                if registration_url:
                    if registration_url.startswith("//"):
                        registration_url = f"https:{registration_url}"
                    elif not registration_url.startswith("http"):
                        registration_url = f"https://www.sap.com{registration_url}"
                else:
                    # Fallback: try to construct from crxPath
                    crx_path = event_item.get("crxPath", "")
                    if crx_path:
                        # Extract event slug from path
                        parts = crx_path.split("/")
                        if "events" in parts:
                            event_idx = parts.index("events")
                            if event_idx + 1 < len(parts):
                                event_slug = parts[event_idx + 1]
                                registration_url = f"https://www.sap.com/events/{event_slug}"
                    else:
                        registration_url = self.base_url
                
                # Image URL
                image_url = (
                    event_item.get("imageUrl")
                    or event_item.get("image")
                    or event_item.get("thumbnailUrl")
                    or event_item.get("thumbnail")
                )
                
                events.append({
                    "title": str(title),
                    "date": event_date or datetime.utcnow(),
                    "city": city if city else "Unknown",
                    "location": location,
                    "description": str(description)[:500] if description else "",
                    "image_url": image_url,
                    "registration_url": registration_url,
                    "source": "SAP",
                })
            
            logger.info(f"Found {len(events)} events from solrsearch API")
            return events
        except Exception as e:
            logger.error(f"Error scraping from solrsearch API: {e}")
            return []

    def scrape_events(self):
        try:
            # 1) Try solrsearch API first (most reliable)
            events = self.scrape_events_from_solrsearch()
            if events:
                return events
            
            # 2) Fallback to configured JSON API if set
            if self.api_url:
                logger.info(f"Scraping events from JSON API: {self.api_url}")
                response = self.session.get(self.api_url, timeout=30)
                response.raise_for_status()
                data = response.json()
                events = self._extract_events_from_json_tree(data)
                logger.info(f"Found {len(events)} events from JSON API")
                if events:
                    return events

            # 3) Fallback to HTML scraping of the public finder page
            logger.info(f"Scraping events from HTML page {self.base_url}")
            response = self.session.get(self.base_url, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, "html.parser")
            event_cards = soup.find_all(
                class_=re.compile(r"event|card|item|tile", re.I)
            )

            if not event_cards:
                event_cards = soup.find_all("article")

            if not event_cards:
                event_cards = soup.find_all(
                    "div", class_=re.compile(r"content|listing", re.I)
                )

            events: List[Dict[str, Any]] = []
            for card in event_cards:
                event_data = self.extract_event_details(card)
                if event_data:
                    events.append(event_data)

            logger.info(f"Found {len(events)} events from HTML")
            return events
        except Exception as e:
            logger.error(f"Error scraping SAP events: {e}")
            return []
    
    def save_events(self, db: Session, events):
        saved_count = 0
        updated_count = 0
        skipped_count = 0
        seen_in_batch = set()  # Track events we've already processed in this batch
        
        for event_data in events:
            # Create unique key for this event
            event_key = (event_data['title'], event_data['date'], event_data['city'])
            
            # Skip if we've already processed this exact event in this batch
            if event_key in seen_in_batch:
                skipped_count += 1
                continue
            
            seen_in_batch.add(event_key)
            
            try:
                # Check for existing event by title, date, and city (matching unique constraint)
                existing = db.query(Event).filter(
                    Event.title == event_data['title'],
                    Event.date == event_data['date'],
                    Event.city == event_data['city']
                ).first()
                
                if existing:
                    # Update existing event with new data (especially registration_url)
                    if event_data.get('registration_url') and event_data['registration_url'] != existing.registration_url:
                        existing.registration_url = event_data['registration_url']
                    if event_data.get('location') and event_data['location'] != existing.location:
                        existing.location = event_data['location']
                    if event_data.get('description') and event_data['description'] != existing.description:
                        existing.description = event_data['description']
                    if event_data.get('image_url') and event_data['image_url'] != existing.image_url:
                        existing.image_url = event_data['image_url']
                    updated_count += 1
                else:
                    # Create new event
                    event = Event(**event_data)
                    db.add(event)
                    saved_count += 1
                    
            except Exception as e:
                logger.error(f"Error saving event '{event_data.get('title', 'Unknown')[:50]}': {e}")
                skipped_count += 1
                continue
        
        try:
            db.commit()
            logger.info(f"Saved {saved_count} new events, updated {updated_count} existing events, skipped {skipped_count} duplicates")
        except Exception as e:
            logger.error(f"Error committing events: {e}")
            db.rollback()
        
        return saved_count

def run_scraper():
    from database import SessionLocal
    scraper = SAPEventScraper()
    db = SessionLocal()
    try:
        events = scraper.scrape_events()
        if events:
            saved = scraper.save_events(db, events)
            logger.info(f"Scraping completed. Saved {saved} new events.")
        else:
            logger.warning("No events found during scraping.")
    finally:
        db.close()

if __name__ == "__main__":
    run_scraper()