from fastapi import APIRouter, Depends, status, HTTPException
from ...schemas.events import NetworkEvent, PredictionResponse
from ...db.database import Session, get_db
from ...services.scoring_service import generate_prediction

# Allows the endpoint to be defined outside main.py
router = APIRouter(prefix="/predictions", tags=["predictions"])

@router.post("/predict", response_model=PredictionResponse, status_code = status.HTTP_201_CREATED, responses={status.HTTP_500_INTERNAL_SERVER_ERROR: {"description": "Failed to generate prediction"}})
def predict(network_event: NetworkEvent, db: Session = Depends(get_db)):
    try:
        # Create the prediction in the database
        prediction = generate_prediction(network_event, db)
        # Return the prediction details
        return prediction
    # Handle exceptions and return appropriate HTTP responses
    except HTTPException:
        raise
    # Handle any other unexpected exceptions
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

# use @router.get instead of @app.get to define the endpoint
@router.get("/")
def get_predictions():
    return {"prediction": "threat detected"}
