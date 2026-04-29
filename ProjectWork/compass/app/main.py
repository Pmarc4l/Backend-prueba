from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from .database import Base, engine, get_db
from . import schemas, crud, services
from .ticketmaster import get_events_italy, get_events_map, get_events_by_date

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Concert Compass MVP")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    errors = []
    for err in exc.errors():
        field = " -> ".join(str(x) for x in err.get("loc", []))
        errors.append({"field": field, "message": err.get("msg", "Valore non valido")})
    return JSONResponse(status_code=422, content={"detail": "Errori di validazione.", "errors": errors})

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/guest-answers", response_model=schemas.GuestAnswerRead)
def save_guest_answers(payload: schemas.GuestAnswerCreate, db: Session = Depends(get_db)):
    try:
        return crud.save_guest_answer(db, payload)
    except IntegrityError:
        raise HTTPException(status_code=409, detail="Sessione già presente.")
    except SQLAlchemyError:
        raise HTTPException(status_code=500, detail="Errore interno del server.")

@app.get("/recommendations/{session_id}")
def recommendations(session_id: str, db: Session = Depends(get_db)):
    try:
        results = services.get_recommendations_for_session(db, session_id)
        if not results:
            raise HTTPException(status_code=404, detail="Sessione guest non trovata o nessun evento disponibile.")
        return results
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=500, detail="Errore interno del server.")

@app.get("/events")
def get_events(db: Session = Depends(get_db)):
    try:
        events = crud.get_all_events(db)
        return events
    except SQLAlchemyError:
        raise HTTPException(status_code=500, detail="Errore interno del server.")

@app.get("/ticketmaster/events")
def ticketmaster_events(keyword: str = ""):
    data = get_events_italy(keyword)
    events = data.get("_embedded", {}).get("events", [])
    result = []
    for e in events:
        result.append({
            "name": e.get("name"),
            "date": e.get("dates", {}).get("start", {}).get("localDate"),
            "city": e.get("_embedded", {}).get("venues", [{}])[0].get("city", {}).get("name"),
            "venue": e.get("_embedded", {}).get("venues", [{}])[0].get("name"),
            "url": e.get("url")
        })
    return result

@app.get("/ticketmaster/events/map")
def ticketmaster_map(keyword: str = ""):
    return get_events_map(keyword)
@app.get("/ticketmaster/events/calendar")
def ticketmaster_calendar(date: str, keyword: str = ""):
    return get_events_by_date(date, keyword)

@app.post("/favorites")
def add_favorite(payload: schemas.FavoriteCreate, db: Session = Depends(get_db)):
    return crud.add_favorite(db, payload)

@app.get("/favorites/{user_email}")
def get_favorites(user_email: str, db: Session = Depends(get_db)):
    return crud.get_favorites(db, user_email)

@app.post("/register", response_model=schemas.UserRead)
def register(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = crud.get_user_by_email(db, payload.email)
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered.")
    return crud.create_user(db, payload.name, payload.surname, payload.email, payload.password)

@app.post("/login")
def login(payload: schemas.UserLogin, db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, payload.email)
    if not user or user.password != payload.password:
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    return {"message": "Login successful", "email": user.email, "name": user.name}