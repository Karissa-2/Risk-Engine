from fastapi import Depends
from ..db.database import Session, get_db
from ..db.models import Prediction
from sqlalchemy import select

def create_prediction(db: Session = Depends(get_db), eventId: int = 0, riskProbability: float = 0, riskLevel: str = "None") -> Prediction:
    prediction = Prediction(event_id=eventId, risk_probability=riskProbability, risk_level=riskLevel)
    db.add(prediction)
    db.flush()
    return prediction

def get_predictions(db: Session = Depends(get_db)):
    statement = select(Prediction).order_by(Prediction.prediction_id.desc())
    predictions_all = db.scalars(statement).all()
    return predictions_all

def get_prediction_by_id(db: Session = Depends(get_db), prediction_id: int = 0):
    prediction = db.get(Prediction, prediction_id)
    return prediction