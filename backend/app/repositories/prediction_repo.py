from fastapi import Depends
from ..db.database import Session, get_db
from ..db.models import Prediction

def create_prediction(db: Session = Depends(get_db), eventId: int = 0, riskProbability: float = 0, riskLevel: str = "None") -> Prediction:
    prediction = Prediction(event_id=eventId, risk_probability=riskProbability, risk_level=riskLevel)
    db.add(prediction)
    db.flush()
    return prediction
