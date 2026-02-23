"""
Training Script for Machine Learning Models
Trains Isolation Forest and SVM models on sample data
"""
import numpy as np
import pandas as pd
import logging
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from src.ais_processor import AISProcessor
from src.anomaly_detector import AnomalyDetector
from src.satellite_processor import SatelliteProcessor
from src.feature_extractor import GLCMFeatureExtractor
from src.spill_classifier import SpillClassifier
from utils.helpers import generate_sample_ais_data, create_sample_satellite_image

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def train_anomaly_detector():
    """Train Isolation Forest model for anomaly detection"""
    logger.info("=" * 60)
    logger.info("Training Anomaly Detection Model (Isolation Forest)")
    logger.info("=" * 60)
    
    # Generate or load training data
    logger.info("Generating sample AIS data...")
    df = generate_sample_ais_data(n_records=2000, n_vessels=100)
    
    # Process AIS data
    processor = AISProcessor()
    df_processed, X = processor.process(data=df)
    
    # Train model
    detector = AnomalyDetector()
    detector.train(X, contamination=0.1)
    
    logger.info("Anomaly detection model training completed!")
    return detector


def train_spill_classifier():
    """Train SVM model for oil spill classification"""
    logger.info("=" * 60)
    logger.info("Training Oil Spill Classifier (SVM)")
    logger.info("=" * 60)
    
    # Create sample satellite images
    from config.config import SATELLITE_DATA_DIR
    SATELLITE_DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    logger.info("Creating sample satellite images...")
    
    # Create sample images with and without spills
    n_spill_images = 50
    n_no_spill_images = 50
    
    processor = SatelliteProcessor()
    feature_extractor = GLCMFeatureExtractor()
    
    X_train = []
    y_train = []
    
    # Generate spill images (darker regions)
    logger.info("Generating spill samples...")
    for i in range(n_spill_images):
        # Create image with spill
        image = np.random.rand(256, 256) * 255
        center_y, center_x = 128, 128
        y, x = np.ogrid[:256, :256]
        mask = (x - center_x)**2 + (y - center_y)**2 < 50**2
        image[mask] = image[mask] * 0.2  # Dark spill region
        image = image.astype(np.uint8)
        
        # Extract features
        features = feature_extractor.extract_features(image)
        X_train.append(features)
        y_train.append(1)  # Spill
    
    # Generate no-spill images (normal SAR texture)
    logger.info("Generating no-spill samples...")
    for i in range(n_no_spill_images):
        # Create normal SAR image
        image = np.random.rand(256, 256) * 255
        image = image.astype(np.uint8)
        
        # Extract features
        features = feature_extractor.extract_features(image)
        X_train.append(features)
        y_train.append(0)  # No spill
    
    X_train = np.array(X_train)
    y_train = np.array(y_train)
    
    logger.info(f"Training data shape: {X_train.shape}")
    logger.info(f"Class distribution: {np.bincount(y_train)}")
    
    # Train classifier
    classifier = SpillClassifier()
    classifier.train(X_train, y_train, test_size=0.2)
    
    logger.info("Oil spill classifier training completed!")
    return classifier


def main():
    """Main training function"""
    logger.info("Starting model training...")
    
    try:
        # Train anomaly detector
        anomaly_detector = train_anomaly_detector()
        
        # Train spill classifier
        spill_classifier = train_spill_classifier()
        
        logger.info("=" * 60)
        logger.info("All models trained successfully!")
        logger.info("=" * 60)
        logger.info("Models saved to data/models/")
        
    except Exception as e:
        logger.error(f"Error during training: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
