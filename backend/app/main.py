from fastapi import FastAPI
from .api.routes import health, predictions, orders
from .db.database import engine
from .db.models import Base, Event, Prediction

# Create FastAPI instance
# Add openapi_url later go to FastAPI defition to see how to add openapi_url
app = FastAPI(title="Risk Scoring Engnine API", 
              description="This is a risk scoring engine API", 
              version="1.0.0")

# SQLAlchemy models are created in the database if they don't exist
Base.metadata.create_all(bind=engine)

# Tells FastAPI that the function right below is in charge of handling requests that go to: the path / using a get operation
@app.get("/")
def home():
    return "Hello"

app.include_router(
    health.router, 
    prefix="/api/v1"
)

app.include_router(
    predictions.router,
    prefix="/api/v1"
)

app.include_router(
    orders.router,
    prefix="/api/v1"
)

