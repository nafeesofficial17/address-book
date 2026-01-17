"""
Utility functions for geographic calculations.

This module provides functions to calculate distances between geographic coordinates
using the Haversine formula, which gives the great-circle distance between two points
on a sphere.
"""

import math
from typing import Tuple
import logging

logger = logging.getLogger(__name__)

# Earth's radius in kilometers
EARTH_RADIUS_KM = 6371.0


def haversine_distance(
    lat1: float, 
    lon1: float, 
    lat2: float, 
    lon2: float
) -> float:
    """
    Calculate the great circle distance between two points on Earth using the Haversine formula.
    
    The Haversine formula determines the great-circle distance between two points on a sphere
    given their longitudes and latitudes. This implementation calculates the distance in kilometers.
    
    Args:
        lat1: Latitude of the first point in decimal degrees
        lon1: Longitude of the first point in decimal degrees
        lat2: Latitude of the second point in decimal degrees
        lon2: Longitude of the second point in decimal degrees
        
    Returns:
        Distance between the two points in kilometers
        
    Example:
        >>> haversine_distance(40.7128, -74.0060, 34.0522, -118.2437)
        3936.4  # Distance from New York to Los Angeles
    """
    # Convert decimal degrees to radians
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    # Calculate differences
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    # Haversine formula
    a = (math.sin(dlat / 2) ** 2 + 
         math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2)
    c = 2 * math.asin(math.sqrt(a))
    
    # Calculate distance
    distance = EARTH_RADIUS_KM * c
    
    logger.debug(f"Calculated distance: {distance:.2f} km between "
                f"({lat1}, {lon1}) and ({lat2}, {lon2})")
    
    return distance


def filter_addresses_by_distance(
    addresses: list,
    reference_lat: float,
    reference_lon: float,
    max_distance_km: float
) -> list:
    """
    Filter addresses based on their distance from a reference point.
    
    Args:
        addresses: List of address objects with latitude and longitude attributes
        reference_lat: Reference latitude in decimal degrees
        reference_lon: Reference longitude in decimal degrees
        max_distance_km: Maximum distance in kilometers
        
    Returns:
        List of tuples containing (address, distance) for addresses within the max distance
    """
    results = []
    
    for address in addresses:
        distance = haversine_distance(
            reference_lat, 
            reference_lon,
            address.latitude,
            address.longitude
        )
        
        if distance <= max_distance_km:
            results.append((address, distance))
    
    # Sort by distance (closest first)
    results.sort(key=lambda x: x[1])
    
    logger.info(f"Found {len(results)} addresses within {max_distance_km} km "
               f"of ({reference_lat}, {reference_lon})")
    
    return results
