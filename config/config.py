"""
Configuration settings for the Oil Spill Detection System
"""
import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent.parent

# Data directories
DATA_DIR = BASE_DIR / "data"
AIS_DATA_DIR = DATA_DIR / "ais"
SATELLITE_DATA_DIR = DATA_DIR / "satellite"
NO_SPILL_DATASET_DIR = SATELLITE_DATA_DIR / "no_spill"  # Reference images (no oil spill)
MODELS_DIR = DATA_DIR / "models"

# Create directories if they don't exist
for directory in [DATA_DIR, AIS_DATA_DIR, SATELLITE_DATA_DIR, NO_SPILL_DATASET_DIR, MODELS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# AIS Configuration
AIS_CONFIG = {
    "update_interval": 300,  # seconds (5 minutes)
    "features": ["mmsi", "latitude", "longitude", "sog", "cog", "heading", "draught"],
    "anomaly_threshold": 0.5,  # Isolation Forest contamination parameter
}

# Anomaly Detection Configuration
ANOMALY_CONFIG = {
    "algorithm": "isolation_forest",
    "n_estimators": 100,
    "contamination": 0.1,  # Expected proportion of anomalies
    "random_state": 42,
    "min_samples": 10,  # Minimum samples for anomaly flagging
}

# Satellite Processing Configuration
SATELLITE_CONFIG = {
    "image_type": "SAR",  # Synthetic Aperture Radar
    "patch_size": 64,  # Size of image patches for analysis
    "overlap": 0.5,  # Overlap between patches
    "glcm_distances": [1],  # GLCM distance parameter
    "glcm_angles": [0, 45, 90, 135],  # GLCM angle parameters
}

# GLCM Feature Configuration
# Note: Valid graycoprops properties are: contrast, dissimilarity, homogeneity, energy, correlation, ASM
# Entropy is calculated manually from GLCM
GLCM_CONFIG = {
    "features": ["contrast", "dissimilarity", "homogeneity", "energy", "correlation"],
    "gray_levels": 256,
    "include_entropy": True,  # Calculate entropy manually
}

# SVM Classifier Configuration
SVM_CONFIG = {
    "kernel": "rbf",
    "C": 1.0,
    "gamma": "scale",
    "probability": True,
    "random_state": 42,
}

# Database Configuration
DATABASE_CONFIG = {
    "url": os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR}/oil_spill_detection.db"),
    "echo": False,
}

# Alert Configuration
ALERT_CONFIG = {
    "enabled": True,
    "email_enabled": False,
    "webhook_url": os.getenv("ALERT_WEBHOOK_URL", ""),
    "min_confidence": 0.7,  # Minimum confidence for alert generation
}

# Study Area Configuration
STUDY_AREAS = {
    "mumbai": {
        "name": "Off Mumbai Coast",
        "bbox": {
            "min_lat": 18.5,
            "max_lat": 19.5,
            "min_lon": 72.5,
            "max_lon": 73.5
        },
        "data_url": "https://drive.google.com/file/d/1HUisEfMA20ilODdeoRYVneG2i1ZbRBNB/view?usp=drive_link"
    },
    "gulf_of_mexico": {
        "name": "Gulf of Mexico - North American waters",
        "bbox": {
            "min_lat": 25.0,
            "max_lat": 30.0,
            "min_lon": -97.0,
            "max_lon": -90.0
        },
        "data_url": "https://drive.google.com/file/d/1_iEcojaZNaezOqKwxHtCenjgOW58lPgA/view?usp=drive_link"
    }
}

# Web Interface Configuration
WEB_CONFIG = {
    "host": "0.0.0.0",
    "port": 5000,
    "debug": True,
}
