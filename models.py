"""
Database models for the Address Book application.

This module defines the SQLAlchemy ORM models for storing address information
in the SQLite database.
"""

from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from database import Base


class Address(Base):
    """
    Address model representing a physical address with coordinates.
    
    Attributes:
        id: Unique identifier for the address
        street: Street address
        city: City name
        state: State or province
        country: Country name
        postal_code: Postal or ZIP code
        latitude: Geographic latitude coordinate (-90 to 90)
        longitude: Geographic longitude coordinate (-180 to 180)
        created_at: Timestamp when the address was created
        updated_at: Timestamp when the address was last updated
    """
    
    __tablename__ = "addresses"
    
    id = Column(Integer, primary_key=True, index=True)
    street = Column(String, nullable=False)
    city = Column(String, nullable=False)
    state = Column(String, nullable=False)
    country = Column(String, nullable=False)
    postal_code = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Address(id={self.id}, city={self.city}, country={self.country})>"
