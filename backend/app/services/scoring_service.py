from ..repositories.event_repo import create_event
from ..repositories.prediction_repo import create_prediction

def generate_prediction(network_event, db):
    try:
        # Create the event in the database
        event = create_event(network_event, db)
        
        # Here you would typically call your scoring engine to get the risk probability and level
        # For demonstration purposes, let's assume we have a function `score_event` that does this
        risk_probability, risk_level = 0.9, "High" #score_event(network_event)
        
        # Create the prediction in the database
        prediction = create_prediction(db, eventId=event.event_id, riskProbability=risk_probability, riskLevel=risk_level)

        # Commit the transaction to save both event and prediction
        db.commit()
        db.refresh(prediction)
        return prediction
    except Exception as e:
        db.rollback()
        raise e