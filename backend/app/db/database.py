import os
from dotenv import load_dotenv
from collections.abc import Generator
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

load_dotenv()

# Load Database URL
DATABASE_URL = os.environ["DATABASE_URL"]

# Create the SQLAlchemy engine
engine = create_engine(DATABASE_URL, 
                       connect_args={"sslmode": "require"},
                       pool_pre_ping=True)

# Create a session factory
SessionLocal = sessionmaker(bind=engine) #, autoflush=False)

# Dependency to get a database session
def get_db() -> Generator[Session, None, None]:
    with SessionLocal() as db:
        db.execute(text("SELECT 1"))
        yield db

# Test the database connection
db = None
try:
    db = SessionLocal()
    # Test the connection by executing a simple query
    # Returns a SQLAlchemy result object
    result = db.execute(text("SELECT 1"))
    print("Database connection successful!")
    # Retrieves the first column of the first row.
    print("Query result:", result.scalar())

except SQLAlchemyError as e:
    print("Database connection failed!")
    print(e)

finally:
    if db is not None:
        db.close()
