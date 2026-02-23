"""
Example Usage Script
Demonstrates how to use the Oil Spill Detection System
"""
import pandas as pd
import logging
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent))

from main import OilSpillDetectionSystem
from utils.helpers import generate_sample_ais_data, create_sample_satellite_image
from config.config import SATELLITE_DATA_DIR

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def example_with_sample_data():
    """Example using generated sample data"""
    logger.info("=" * 60)
    logger.info("EXAMPLE: Oil Spill Detection with Sample Data")
    logger.info("=" * 60)
    
    # Generate sample AIS data
    logger.info("Generating sample AIS data...")
    ais_data = generate_sample_ais_data(n_records=500, n_vessels=20)
    
    # Create sample satellite image
    logger.info("Creating sample satellite image...")
    satellite_image_path = SATELLITE_DATA_DIR / "sample_satellite.tif"
    create_sample_satellite_image(str(satellite_image_path), size=(512, 512))
    
    # Initialize system
    logger.info("Initializing detection system...")
    system = OilSpillDetectionSystem(study_area="mumbai")
    
    # Run detection
    logger.info("Running detection pipeline...")
    results = system.run(
        ais_data=ais_data,
        satellite_image_path=str(satellite_image_path)
    )
    
    # Print results
    logger.info("\n" + "=" * 60)
    logger.info("RESULTS SUMMARY")
    logger.info("=" * 60)
    logger.info(f"AIS Records Processed: {results['ais_records']}")
    logger.info(f"Anomalies Detected: {results['anomalies']}")
    logger.info(f"Spill Detections: {sum(1 for r in results['detections'] if r['is_spill'])}")
    logger.info(f"Alerts Generated: {results['alerts']}")
    
    return results


def example_with_csv_file():
    """Example using AIS data from CSV file"""
    logger.info("=" * 60)
    logger.info("EXAMPLE: Oil Spill Detection with CSV File")
    logger.info("=" * 60)
    
    # Note: Replace with your actual AIS data file path
    ais_file_path = "data/ais/your_ais_data.csv"
    
    if not Path(ais_file_path).exists():
        logger.warning(f"AIS file not found: {ais_file_path}")
        logger.info("Please provide a CSV file with columns: mmsi, timestamp, latitude, longitude, sog, cog, heading, draught")
        return None
    
    # Initialize system
    system = OilSpillDetectionSystem(study_area="mumbai")
    
    # Run detection
    results = system.run(
        ais_file_path=ais_file_path,
        satellite_image_path="data/satellite/your_satellite_image.tif"  # Optional
    )
    
    return results


def example_anomaly_detection_only():
    """Example focusing only on AIS anomaly detection"""
    logger.info("=" * 60)
    logger.info("EXAMPLE: AIS Anomaly Detection Only")
    logger.info("=" * 60)
    
    # Generate sample data
    ais_data = generate_sample_ais_data(n_records=300, n_vessels=15)
    
    # Initialize system
    system = OilSpillDetectionSystem()
    
    # Process AIS data only
    df_result, anomaly_vessels = system.process_ais_data(ais_data=ais_data)
    
    logger.info(f"\nDetected {len(anomaly_vessels)} anomaly records")
    logger.info(f"Affected vessels: {anomaly_vessels['mmsi'].nunique()}")
    
    if len(anomaly_vessels) > 0:
        logger.info("\nAnomaly Summary:")
        logger.info(anomaly_vessels[['mmsi', 'latitude', 'longitude', 'anomaly_score']].head())
    
    return df_result, anomaly_vessels


if __name__ == "__main__":
    # Run example with sample data
    example_with_sample_data()
    
    # Uncomment to run other examples:
    # example_anomaly_detection_only()
    # example_with_csv_file()
