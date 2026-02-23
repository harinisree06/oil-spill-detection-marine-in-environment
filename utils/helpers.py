"""
Utility Helper Functions
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Tuple
import logging

logger = logging.getLogger(__name__)


def generate_sample_ais_data(n_records: int = 1000, n_vessels: int = 50) -> pd.DataFrame:
    """
    Generate sample AIS data for testing
    
    Args:
        n_records: Number of AIS records to generate
        n_vessels: Number of unique vessels
        
    Returns:
        DataFrame with sample AIS data
    """
    np.random.seed(42)
    
    # Generate vessel MMSIs
    mmsis = [f"{np.random.randint(100000000, 999999999)}" for _ in range(n_vessels)]
    
    records = []
    base_time = datetime.now() - timedelta(days=1)
    
    for i in range(n_records):
        mmsi = np.random.choice(mmsis)
        timestamp = base_time + timedelta(minutes=i * 5)
        
        # Normal vessel behavior
        if np.random.random() > 0.1:  # 90% normal behavior
            lat = 19.0 + np.random.normal(0, 0.1)
            lon = 72.8 + np.random.normal(0, 0.1)
            sog = np.random.uniform(5, 20)  # Speed 5-20 knots
            cog = np.random.uniform(0, 360)
            heading = cog + np.random.normal(0, 10)
            draught = np.random.uniform(5, 15)
        else:  # 10% anomalous behavior
            lat = 19.0 + np.random.normal(0, 0.5)
            lon = 72.8 + np.random.normal(0, 0.5)
            sog = np.random.uniform(0, 2)  # Very slow or stopped
            cog = np.random.uniform(0, 360)
            heading = cog + np.random.normal(0, 45)  # Erratic heading
            draught = np.random.uniform(5, 15)
        
        records.append({
            "mmsi": mmsi,
            "timestamp": timestamp,
            "latitude": lat,
            "longitude": lon,
            "sog": sog,
            "cog": cog,
            "heading": heading,
            "draught": draught
        })
    
    df = pd.DataFrame(records)
    logger.info(f"Generated {len(df)} sample AIS records")
    return df


def lat_lon_to_pixel(lat: float, lon: float, image_bounds: dict, image_shape: Tuple[int, int]) -> Tuple[int, int]:
    """
    Convert latitude/longitude to pixel coordinates
    
    Args:
        lat: Latitude
        lon: Longitude
        image_bounds: Dictionary with 'min_lat', 'max_lat', 'min_lon', 'max_lon'
        image_shape: Tuple of (height, width) in pixels
        
    Returns:
        Tuple of (row, col) pixel coordinates
    """
    height, width = image_shape
    
    # Normalize coordinates
    lat_norm = (lat - image_bounds["min_lat"]) / (image_bounds["max_lat"] - image_bounds["min_lat"])
    lon_norm = (lon - image_bounds["min_lon"]) / (image_bounds["max_lon"] - image_bounds["min_lon"])
    
    # Convert to pixel coordinates
    row = int((1 - lat_norm) * height)  # Inverted because image origin is top-left
    col = int(lon_norm * width)
    
    # Clamp to image bounds
    row = max(0, min(height - 1, row))
    col = max(0, min(width - 1, col))
    
    return row, col


def create_sample_satellite_image(output_path: str, size: Tuple[int, int] = (512, 512)):
    """
    Create a sample satellite image for testing
    
    Args:
        output_path: Path to save the image
        size: Image dimensions (height, width)
    """
    import cv2
    
    # Create random SAR-like image
    np.random.seed(42)
    image = np.random.rand(*size) * 255
    
    # Add some structure (simulate oil spill as darker region)
    center_y, center_x = size[0] // 2, size[1] // 2
    y, x = np.ogrid[:size[0], :size[1]]
    mask = (x - center_x)**2 + (y - center_y)**2 < (size[0] // 4)**2
    image[mask] = image[mask] * 0.3  # Darker region (potential spill)
    
    # Convert to uint8
    image = image.astype(np.uint8)
    
    # Save
    cv2.imwrite(output_path, image)
    logger.info(f"Created sample satellite image: {output_path}")


def calculate_haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate distance between two points using Haversine formula
    
    Args:
        lat1, lon1: First point coordinates
        lat2, lon2: Second point coordinates
        
    Returns:
        Distance in nautical miles
    """
    R = 3440  # Earth radius in nautical miles
    
    lat1_rad = np.radians(lat1)
    lat2_rad = np.radians(lat2)
    dlat = np.radians(lat2 - lat1)
    dlon = np.radians(lon2 - lon1)
    
    a = (np.sin(dlat / 2) ** 2 + 
         np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(dlon / 2) ** 2)
    c = 2 * np.arcsin(np.sqrt(a))
    distance = R * c
    
    return distance
