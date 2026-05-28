from sqlalchemy import Column, Integer, String, Text, Numeric, Date, ForeignKey, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Region(Base):
    __tablename__ = "regions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    country = Column(String(100), nullable=False)
    description = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships — SQLAlchemy lets you navigate between tables like Python objects
    hotels = relationship("Hotel", back_populates="region")
    attractions = relationship("Attraction", back_populates="region")
    visitors = relationship("Visitor", back_populates="region")


class Hotel(Base):
    __tablename__ = "hotels"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    region_id = Column(Integer, ForeignKey("regions.id"), nullable=False)
    stars = Column(Integer)
    total_rooms = Column(Integer)
    created_at = Column(TIMESTAMP, server_default=func.now())

    region = relationship("Region", back_populates="hotels")


class Attraction(Base):
    __tablename__ = "attractions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    region_id = Column(Integer, ForeignKey("regions.id"), nullable=False)
    category = Column(String(50))
    entry_fee = Column(Numeric(8, 2))
    created_at = Column(TIMESTAMP, server_default=func.now())

    region = relationship("Region", back_populates="attractions")


class Visitor(Base):
    __tablename__ = "visitors"

    id = Column(Integer, primary_key=True, index=True)
    region_id = Column(Integer, ForeignKey("regions.id"), nullable=False)
    visit_date = Column(Date, nullable=False)
    visitor_count = Column(Integer, nullable=False)
    nationality = Column(String(100))
    created_at = Column(TIMESTAMP, server_default=func.now())

    region = relationship("Region", back_populates="visitors")