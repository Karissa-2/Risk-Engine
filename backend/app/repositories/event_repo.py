from fastapi import Depends
from ..db.database import Session, get_db
from ..schemas.events import NetworkEvent
from ..db.models import Event

def create_event(network_event: NetworkEvent, db: Session = Depends(get_db)) -> Event:
    event = Event(**network_event.model_dump())
    db.add(event)
    db.flush()
    return event
