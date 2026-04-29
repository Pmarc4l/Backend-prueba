import requests

API_KEY = "OleLfNgnfrWvosjZV05DDZGFBni5HgUJ"

def get_events_italy(keyword=""):
    url = "https://app.ticketmaster.com/discovery/v2/events.json"
    params = {
        "apikey": API_KEY,
        "countryCode": "IT",
        "keyword": keyword,
        "size": 20
    }
    response = requests.get(url, params=params)
    return response.json()

def get_events_map(keyword=""):
    data = get_events_italy(keyword)
    events = data.get("_embedded", {}).get("events", [])
    result = []
    for e in events:
        venues = e.get("_embedded", {}).get("venues", [{}])
        venue = venues[0] if venues else {}
        lat = venue.get("location", {}).get("latitude")
        lng = venue.get("location", {}).get("longitude")
        if lat and lng:
            result.append({
                "name": e.get("name"),
                "latitude": float(lat),
                "longitude": float(lng),
                "venue": venue.get("name"),
                "city": venue.get("city", {}).get("name"),
                "date": e.get("dates", {}).get("start", {}).get("localDate")
            })
    return result

def get_events_by_date(date, keyword=""):
    data = get_events_italy(keyword)
    events = data.get("_embedded", {}).get("events", [])
    result = []
    for e in events:
        event_date = e.get("dates", {}).get("start", {}).get("localDate")
        if event_date == date:
            result.append({
                "name": e.get("name"),
                "date": event_date,
                "venue": e.get("_embedded", {}).get("venues", [{}])[0].get("name"),
                "city": e.get("_embedded", {}).get("venues", [{}])[0].get("city", {}).get("name")
            })
    return result

