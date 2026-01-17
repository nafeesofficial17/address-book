"""
Address Book API - FastAPI Application

This is the main application file that defines all API endpoints for the address book.
The application provides CRUD operations for addresses and allows searching for addresses
within a specified distance from given coordinates.

Author: Interview Assignment Submission
Date: January 2026
"""

from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
import logging
from contextlib import asynccontextmanager

import models
import schemas
import crud
import utils
from database import engine, get_db, Base

# Configure logging with a clean format
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for application startup and shutdown events.
    Creates database tables on startup.
    """
    logger.info("Starting up Address Book API...")
    # Create database tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully")
    yield
    logger.info("Shutting down Address Book API...")


# Initialize FastAPI application
app = FastAPI(
    title="Address Book API",
    description="A RESTful API for managing addresses with geographic coordinates and distance-based search capabilities",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint providing API information.
    
    Returns basic information about the API and available documentation.
    """
    return {
        "message": "Welcome to the Address Book API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.post("/addresses/", response_model=schemas.AddressResponse, status_code=201, tags=["Addresses"])
def create_new_address(
    address: schemas.AddressCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new address in the database.
    
    Args:
        address: Address data including street, city, state, country, postal code, and coordinates
        
    Returns:
        The created address with generated ID and timestamps
        
    Raises:
        HTTPException: If there's an error creating the address
    """
    try:
        logger.info(f"Creating new address in {address.city}, {address.country}")
        new_address = crud.create_address(db=db, address=address)
        return new_address
    except Exception as e:
        logger.error(f"Failed to create address: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error creating address: {str(e)}")


@app.get("/addresses/", response_model=List[schemas.AddressResponse], tags=["Addresses"])
def list_addresses(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=500, description="Maximum number of records to return"),
    db: Session = Depends(get_db)
):
    """
    Retrieve a list of all addresses with pagination.
    
    Args:
        skip: Number of records to skip (default: 0)
        limit: Maximum number of records to return (default: 100, max: 500)
        
    Returns:
        List of addresses
    """
    logger.info(f"Retrieving addresses (skip={skip}, limit={limit})")
    addresses = crud.get_addresses(db=db, skip=skip, limit=limit)
    return addresses


@app.get("/addresses/{address_id}", response_model=schemas.AddressResponse, tags=["Addresses"])
def get_address_by_id(
    address_id: int,
    db: Session = Depends(get_db)
):
    """
    Retrieve a specific address by its ID.
    
    Args:
        address_id: The unique identifier of the address
        
    Returns:
        The requested address
        
    Raises:
        HTTPException: If the address is not found (404)
    """
    logger.info(f"Retrieving address with ID: {address_id}")
    address = crud.get_address(db=db, address_id=address_id)
    
    if address is None:
        logger.warning(f"Address with ID {address_id} not found")
        raise HTTPException(status_code=404, detail=f"Address with ID {address_id} not found")
    
    return address


@app.put("/addresses/{address_id}", response_model=schemas.AddressResponse, tags=["Addresses"])
def update_existing_address(
    address_id: int,
    address_update: schemas.AddressUpdate,
    db: Session = Depends(get_db)
):
    """
    Update an existing address.
    
    Allows partial updates - only the fields provided will be updated.
    
    Args:
        address_id: The unique identifier of the address to update
        address_update: Address data to update (all fields are optional)
        
    Returns:
        The updated address
        
    Raises:
        HTTPException: If the address is not found (404) or update fails
    """
    logger.info(f"Updating address with ID: {address_id}")
    
    try:
        updated_address = crud.update_address(
            db=db, 
            address_id=address_id, 
            address_update=address_update
        )
        
        if updated_address is None:
            logger.warning(f"Address with ID {address_id} not found for update")
            raise HTTPException(status_code=404, detail=f"Address with ID {address_id} not found")
        
        return updated_address
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update address {address_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error updating address: {str(e)}")


@app.delete("/addresses/{address_id}", status_code=204, tags=["Addresses"])
def delete_existing_address(
    address_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete an address from the database.
    
    Args:
        address_id: The unique identifier of the address to delete
        
    Returns:
        No content on successful deletion
        
    Raises:
        HTTPException: If the address is not found (404) or deletion fails
    """
    logger.info(f"Deleting address with ID: {address_id}")
    
    try:
        success = crud.delete_address(db=db, address_id=address_id)
        
        if not success:
            logger.warning(f"Address with ID {address_id} not found for deletion")
            raise HTTPException(status_code=404, detail=f"Address with ID {address_id} not found")
        
        return None
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete address {address_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error deleting address: {str(e)}")


@app.get("/addresses/nearby/search", response_model=List[schemas.AddressDistance], tags=["Addresses"])
def search_nearby_addresses(
    latitude: float = Query(..., ge=-90, le=90, description="Reference latitude coordinate"),
    longitude: float = Query(..., ge=-180, le=180, description="Reference longitude coordinate"),
    distance_km: float = Query(..., gt=0, le=20000, description="Maximum distance in kilometers"),
    db: Session = Depends(get_db)
):
    """
    Search for addresses within a specified distance from given coordinates.
    
    Uses the Haversine formula to calculate great-circle distances between the reference
    point and all addresses in the database.
    
    Args:
        latitude: Reference point latitude (-90 to 90)
        longitude: Reference point longitude (-180 to 180)
        distance_km: Maximum distance in kilometers (must be positive, max 20000 km)
        
    Returns:
        List of addresses within the specified distance, sorted by distance (closest first)
        Each address includes the calculated distance in kilometers
        
    Example:
        GET /addresses/nearby/search?latitude=40.7128&longitude=-74.0060&distance_km=50
    """
    logger.info(f"Searching for addresses within {distance_km} km of ({latitude}, {longitude})")
    
    try:
        # Get all addresses from database
        all_addresses = crud.get_all_addresses(db=db)
        
        # Filter addresses by distance
        nearby_addresses = utils.filter_addresses_by_distance(
            addresses=all_addresses,
            reference_lat=latitude,
            reference_lon=longitude,
            max_distance_km=distance_km
        )
        
        # Format response with distance information
        response = []
        for address, distance in nearby_addresses:
            address_dict = {
                "id": address.id,
                "street": address.street,
                "city": address.city,
                "state": address.state,
                "country": address.country,
                "postal_code": address.postal_code,
                "latitude": address.latitude,
                "longitude": address.longitude,
                "created_at": address.created_at,
                "updated_at": address.updated_at,
                "distance_km": round(distance, 2)
            }
            response.append(schemas.AddressDistance(**address_dict))
        
        logger.info(f"Found {len(response)} addresses within specified distance")
        return response
        
    except Exception as e:
        logger.error(f"Error searching nearby addresses: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error searching addresses: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    # Run the application using uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
