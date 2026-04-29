from sqlalchemy.orm import Session
from . import crud
from .ticketmaster import get_events_italy


def get_recommendations_for_session(db: Session, session_id: str):
    guest = crud.get_guest_answer_by_session(db, session_id)
    print(f"Session searched: {session_id}")
    print(f"Guest found: {guest}")
    if not guest:
        return []

    keyword = guest.favorite_artist_or_band
    print(f"Keyword: {keyword}")
    data = get_events_italy(keyword)
    events = data.get("_embedded", {}).get("events", [])
    print(f"Events found: {len(events)}")

    result = []
    for e in events:
        result.append({
            "name": e.get("name"),
            "date": e.get("dates", {}).get("start", {}).get("localDate"),
            "city": e.get("_embedded", {}).get("venues", [{}])[0].get("city", {}).get("name"),
            "venue": e.get("_embedded", {}).get("venues", [{}])[0].get("name"),
            "url": e.get("url")
        })

    print(f"Result built: {result}")
    return result