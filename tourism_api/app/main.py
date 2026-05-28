from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from datetime import date, datetime
from decimal import Decimal

from app.database import get_db
from app.models import Region, Hotel, Attraction, Visitor

# This creates the FastAPI app — and automatically creates the Swagger UI at /docs
app = FastAPI(
    title="Tourism API",
    description="API for accessing tourism data across regions",
    version="1.0.0"
)


# ─────────────────────────────────────────
# SCHEMAS (Pydantic)
# These define what the API response looks like
# SQLAlchemy models = DB shape
# Pydantic schemas = API response shape
# ─────────────────────────────────────────

class RegionOut(BaseModel):
    id: int
    name: str
    country: str
    description: str | None
    created_at: datetime | None

    class Config:
        from_attributes = True


class HotelOut(BaseModel):
    id: int
    name: str
    region_id: int
    stars: int | None
    total_rooms: int | None
    created_at: datetime | None

    class Config:
        from_attributes = True


class AttractionOut(BaseModel):
    id: int
    name: str
    region_id: int
    category: str | None
    entry_fee: Decimal | None
    created_at: datetime | None

    class Config:
        from_attributes = True


class VisitorOut(BaseModel):
    id: int
    region_id: int
    visit_date: date
    visitor_count: int
    nationality: str | None
    created_at: datetime | None

    class Config:
        from_attributes = True
        
        
        
# ─────────────────────────────────────────
# INPUT SCHEMAS (what the caller sends us)
# ─────────────────────────────────────────

class RegionIn(BaseModel):
    name: str
    country: str
    description: str | None = None


class HotelIn(BaseModel):
    name: str
    region_id: int
    stars: int | None = None
    total_rooms: int | None = None


class AttractionIn(BaseModel):
    name: str
    region_id: int
    category: str | None = None
    entry_fee: float | None = None


class VisitorIn(BaseModel):
    region_id: int
    visit_date: date
    visitor_count: int
    nationality: str | None = None


# ─────────────────────────────────────────
# ROUTES
# Each function below = one API endpoint
# ─────────────────────────────────────────

@app.get("/")
def root():
    return {"message": "Tourism API is running. Visit /docs for Swagger UI."}


# --- REGIONS ---

@app.get("/regions", response_model=List[RegionOut], tags=["Regions"])
def get_regions(db: Session = Depends(get_db)):
    """Get all regions."""
    return db.query(Region).all()


@app.get("/regions/{region_id}", response_model=RegionOut, tags=["Regions"])
def get_region(region_id: int, db: Session = Depends(get_db)):
    """Get a single region by ID."""
    region = db.query(Region).filter(Region.id == region_id).first()
    if not region:
        raise HTTPException(status_code=404, detail="Region not found")
    return region


# --- HOTELS ---

@app.get("/hotels", response_model=List[HotelOut], tags=["Hotels"])
def get_hotels(db: Session = Depends(get_db)):
    """Get all hotels."""
    return db.query(Hotel).all()


@app.get("/hotels/{hotel_id}", response_model=HotelOut, tags=["Hotels"])
def get_hotel(hotel_id: int, db: Session = Depends(get_db)):
    """Get a single hotel by ID."""
    hotel = db.query(Hotel).filter(Hotel.id == hotel_id).first()
    if not hotel:
        raise HTTPException(status_code=404, detail="Hotel not found")
    return hotel


@app.get("/regions/{region_id}/hotels", response_model=List[HotelOut], tags=["Hotels"])
def get_hotels_by_region(region_id: int, db: Session = Depends(get_db)):
    """Get all hotels in a specific region."""
    return db.query(Hotel).filter(Hotel.region_id == region_id).all()


# --- ATTRACTIONS ---

@app.get("/attractions", response_model=List[AttractionOut], tags=["Attractions"])
def get_attractions(db: Session = Depends(get_db)):
    """Get all attractions."""
    return db.query(Attraction).all()


@app.get("/attractions/{attraction_id}", response_model=AttractionOut, tags=["Attractions"])
def get_attraction(attraction_id: int, db: Session = Depends(get_db)):
    """Get a single attraction by ID."""
    attraction = db.query(Attraction).filter(Attraction.id == attraction_id).first()
    if not attraction:
        raise HTTPException(status_code=404, detail="Attraction not found")
    return attraction


@app.get("/regions/{region_id}/attractions", response_model=List[AttractionOut], tags=["Attractions"])
def get_attractions_by_region(region_id: int, db: Session = Depends(get_db)):
    """Get all attractions in a specific region."""
    return db.query(Attraction).filter(Attraction.region_id == region_id).all()


# --- VISITORS ---

@app.get("/visitors", response_model=List[VisitorOut], tags=["Visitors"])
def get_visitors(db: Session = Depends(get_db)):
    """Get all visitor records."""
    return db.query(Visitor).all()


@app.get("/regions/{region_id}/visitors", response_model=List[VisitorOut], tags=["Visitors"])
def get_visitors_by_region(region_id: int, db: Session = Depends(get_db)):
    """Get all visitor records for a specific region."""
    return db.query(Visitor).filter(Visitor.region_id == region_id).all()




# ─────────────────────────────────────────
# POST ROUTES — create new records
# ─────────────────────────────────────────

@app.post("/regions", response_model=RegionOut, tags=["Regions"])
def create_region(payload: RegionIn, db: Session = Depends(get_db)):
    """Create a new region."""
    new_region = Region(
        name=payload.name,
        country=payload.country,
        description=payload.description
    )
    db.add(new_region)       # stage the insert
    db.commit()              # run INSERT INTO tourism.regions ...
    db.refresh(new_region)   # fetch the new record back (to get the generated id)
    return new_region


@app.post("/hotels", response_model=HotelOut, tags=["Hotels"])
def create_hotel(payload: HotelIn, db: Session = Depends(get_db)):
    """Create a new hotel."""
    # First verify the region exists
    region = db.query(Region).filter(Region.id == payload.region_id).first()
    if not region:
        raise HTTPException(status_code=404, detail="Region not found")

    new_hotel = Hotel(
        name=payload.name,
        region_id=payload.region_id,
        stars=payload.stars,
        total_rooms=payload.total_rooms
    )
    db.add(new_hotel)
    db.commit()
    db.refresh(new_hotel)
    return new_hotel


@app.post("/attractions", response_model=AttractionOut, tags=["Attractions"])
def create_attraction(payload: AttractionIn, db: Session = Depends(get_db)):
    """Create a new attraction."""
    region = db.query(Region).filter(Region.id == payload.region_id).first()
    if not region:
        raise HTTPException(status_code=404, detail="Region not found")

    new_attraction = Attraction(
        name=payload.name,
        region_id=payload.region_id,
        category=payload.category,
        entry_fee=payload.entry_fee
    )
    db.add(new_attraction)
    db.commit()
    db.refresh(new_attraction)
    return new_attraction


@app.post("/visitors", response_model=VisitorOut, tags=["Visitors"])
def create_visitor(payload: VisitorIn, db: Session = Depends(get_db)):
    """Create a new visitor record."""
    region = db.query(Region).filter(Region.id == payload.region_id).first()
    if not region:
        raise HTTPException(status_code=404, detail="Region not found")

    new_visitor = Visitor(
        region_id=payload.region_id,
        visit_date=payload.visit_date,
        visitor_count=payload.visitor_count,
        nationality=payload.nationality
    )
    db.add(new_visitor)
    db.commit()
    db.refresh(new_visitor)
    return new_visitor


# ─────────────────────────────────────────
# DELETE ROUTES — remove records
# ─────────────────────────────────────────

@app.delete("/regions/{region_id}", tags=["Regions"])
def delete_region(region_id: int, db: Session = Depends(get_db)):
    """Delete a region by ID."""
    region = db.query(Region).filter(Region.id == region_id).first()
    if not region:
        raise HTTPException(status_code=404, detail="Region not found")

    db.delete(region)
    db.commit()
    return {"message": f"Region {region_id} deleted successfully"}


@app.delete("/hotels/{hotel_id}", tags=["Hotels"])
def delete_hotel(hotel_id: int, db: Session = Depends(get_db)):
    """Delete a hotel by ID."""
    hotel = db.query(Hotel).filter(Hotel.id == hotel_id).first()
    if not hotel:
        raise HTTPException(status_code=404, detail="Hotel not found")

    db.delete(hotel)
    db.commit()
    return {"message": f"Hotel {hotel_id} deleted successfully"}