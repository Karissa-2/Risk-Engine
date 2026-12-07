from fastapi import APIRouter, Depends, status, HTTPException
from ...schemas.events import NetworkEvent, PredictionResponse
from ...db.database import Session, get_db
from ...services.scoring_service import generate_prediction
from ...repositories.prediction_repo import get_predictions, get_prediction_by_id

# Allows the endpoint to be defined outside main.py
router = APIRouter(prefix="/predictions", tags=["predictions"])

@router.post("/predict", 
             response_model=PredictionResponse, 
             status_code = status.HTTP_201_CREATED, 
             responses={status.HTTP_500_INTERNAL_SERVER_ERROR: {"description": "Failed to generate prediction"}})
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
@router.get("/predictions", 
            response_model=list[PredictionResponse], 
            status_code=status.HTTP_200_OK, 
            responses={status.HTTP_500_INTERNAL_SERVER_ERROR: {"description": "Failed to retrieve all predictions"}})
def get_all_predictions(db: Session = Depends(get_db)):
    try:
        predictions = get_predictions(db)
        return predictions
    except HTTPException:
            raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@router.get("/predictions/{prediction_id}", response_model=PredictionResponse, status_code=status.HTTP_200_OK)
def get_prediction(db: Session = Depends(get_db), prediction_id: int = 0):
    prediction = get_prediction_by_id(db, prediction_id)
    if prediction is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Prediction not found")
    return prediction
