"""
Pydantic schemas for request validation and response serialization.

This module defines the data validation models used for API requests and responses.
All address data is validated before being processed or stored.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


class AddressBase(BaseModel):
    """Base schema for address data with validation rules."""
    
    street: str = Field(..., min_length=1, max_length=200, description="Street address")
    city: str = Field(..., min_length=1, max_length=100, description="City name")
    state: str = Field(..., min_length=1, max_length=100, description="State or province")
    country: str = Field(..., min_length=1, max_length=100, description="Country name")
    postal_code: str = Field(..., min_length=1, max_length=20, description="Postal or ZIP code")
    latitude: float = Field(..., ge=-90, le=90, description="Latitude coordinate (-90 to 90)")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude coordinate (-180 to 180)")
    
    @field_validator('street', 'city', 'state', 'country', 'postal_code')
    @classmethod
    def validate_not_empty(cls, v: str) -> str:
        """Ensure string fields are not empty or just whitespace."""
        if not v or not v.strip():
            raise ValueError('Field cannot be empty or contain only whitespace')
        return v.strip()


class AddressCreate(AddressBase):
    """Schema for creating a new address."""
    pass


class AddressUpdate(BaseModel):
    """
    Schema for updating an existing address.
    All fields are optional to allow partial updates.
    """
    
    street: Optional[str] = Field(None, min_length=1, max_length=200)
    city: Optional[str] = Field(None, min_length=1, max_length=100)
    state: Optional[str] = Field(None, min_length=1, max_length=100)
    country: Optional[str] = Field(None, min_length=1, max_length=100)
    postal_code: Optional[str] = Field(None, min_length=1, max_length=20)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    
    @field_validator('street', 'city', 'state', 'country', 'postal_code')
    @classmethod
    def validate_not_empty(cls, v: Optional[str]) -> Optional[str]:
        """Ensure string fields are not empty or just whitespace if provided."""
        if v is not None and (not v or not v.strip()):
            raise ValueError('Field cannot be empty or contain only whitespace')
        return v.strip() if v else v


class AddressResponse(AddressBase):
    """Schema for address responses including database fields."""
    
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class AddressDistance(AddressResponse):
    """Schema for address responses with distance information."""
    
    distance_km: float = Field(..., description="Distance in kilometers from the reference point")
