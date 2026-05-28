from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

# The engine is SQLAlchemy's connection to Postgres
engine = create_engine(DATABASE_URL, connect_args={"options": "-csearch_path=tourism"})

# A session is like a "conversation" with the DB — you open it, query, close it
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class that all our models will inherit from
class Base(DeclarativeBase):
    pass

# This is a dependency — FastAPI will call this to give each request its own DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()