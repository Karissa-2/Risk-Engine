from fastapi import APIRouter, Depends
from ...schemas.events import NetworkEvent, PredictionResponse
from ...db.database import Session, get_db
from ...services.scoring_service import generate_prediction

# Allows the endpoint to be defined outside main.py
router = APIRouter(prefix="/predictions", tags=["predictions"])

@router.post("/predict", response_model=PredictionResponse)
def predict(network_event: NetworkEvent, db: Session = Depends(get_db)):
    # Create the prediction in the database
    prediction = generate_prediction(network_event, db)
    # Return the prediction details
    return prediction

# use @router.get instead of @app.get to define the endpoint
@router.get("/")
def get_predictions():
    return {"prediction": "threat detected"}
