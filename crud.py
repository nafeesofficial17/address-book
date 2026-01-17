"""
CRUD operations for address management.

This module contains all database operations for creating, reading, updating,
and deleting addresses in the SQLite database.
"""

from sqlalchemy.orm import Session
from typing import List, Optional
import logging
import models
import schemas

logger = logging.getLogger(__name__)


def create_address(db: Session, address: schemas.AddressCreate) -> models.Address:
    """
    Create a new address in the database.
    
    Args:
        db: Database session
        address: Address data to create
        
    Returns:
        The created address object
    """
    db_address = models.Address(**address.model_dump())
    
    try:
        db.add(db_address)
        db.commit()
        db.refresh(db_address)
        logger.info(f"Created new address with ID: {db_address.id}")
        return db_address
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating address: {str(e)}")
        raise


def get_address(db: Session, address_id: int) -> Optional[models.Address]:
    """
    Retrieve a single address by ID.
    
    Args:
        db: Database session
        address_id: ID of the address to retrieve
        
    Returns:
        Address object if found, None otherwise
    """
    address = db.query(models.Address).filter(models.Address.id == address_id).first()
    
    if address:
        logger.debug(f"Retrieved address with ID: {address_id}")
    else:
        logger.warning(f"Address with ID {address_id} not found")
    
    return address


def get_addresses(db: Session, skip: int = 0, limit: int = 100) -> List[models.Address]:
    """
    Retrieve a list of addresses with pagination.
    
    Args:
        db: Database session
        skip: Number of records to skip (for pagination)
        limit: Maximum number of records to return
        
    Returns:
        List of address objects
    """
    addresses = db.query(models.Address).offset(skip).limit(limit).all()
    logger.info(f"Retrieved {len(addresses)} addresses")
    return addresses


def update_address(
    db: Session, 
    address_id: int, 
    address_update: schemas.AddressUpdate
) -> Optional[models.Address]:
    """
    Update an existing address.
    
    Args:
        db: Database session
        address_id: ID of the address to update
        address_update: Updated address data
        
    Returns:
        Updated address object if found, None otherwise
    """
    db_address = db.query(models.Address).filter(models.Address.id == address_id).first()
    
    if not db_address:
        logger.warning(f"Address with ID {address_id} not found for update")
        return None
    
    # Update only the fields that were provided
    update_data = address_update.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(db_address, field, value)
    
    try:
        db.commit()
        db.refresh(db_address)
        logger.info(f"Updated address with ID: {address_id}")
        return db_address
    except Exception as e:
        db.rollback()
        logger.error(f"Error updating address {address_id}: {str(e)}")
        raise


def delete_address(db: Session, address_id: int) -> bool:
    """
    Delete an address from the database.
    
    Args:
        db: Database session
        address_id: ID of the address to delete
        
    Returns:
        True if deleted successfully, False if address not found
    """
    db_address = db.query(models.Address).filter(models.Address.id == address_id).first()
    
    if not db_address:
        logger.warning(f"Address with ID {address_id} not found for deletion")
        return False
    
    try:
        db.delete(db_address)
        db.commit()
        logger.info(f"Deleted address with ID: {address_id}")
        return True
    except Exception as e:
        db.rollback()
        logger.error(f"Error deleting address {address_id}: {str(e)}")
        raise


def get_all_addresses(db: Session) -> List[models.Address]:
    """
    Retrieve all addresses from the database (for distance calculations).
    
    Args:
        db: Database session
        
    Returns:
        List of all address objects
    """
    return db.query(models.Address).all()
