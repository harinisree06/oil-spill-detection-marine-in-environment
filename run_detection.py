"""
Quick Run Script - Run Oil Spill Detection with Your Data
"""
import sys
from pathlib import Path
import logging

sys.path.append(str(Path(__file__).parent))

from main import OilSpillDetectionSystem

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Run detection with your AIS data"""
    
    # Step 1: Check if AIS file exists
    ais_file = Path("data/ais/ais_data.csv")
    if not ais_file.exists():
        logger.error(f"AIS file not found: {ais_file}")
        logger.info("Please ensure your AIS CSV is at: data/ais/ais_data.csv")
        return
    
    logger.info(f"✓ Found AIS file: {ais_file}")
    
    # Step 2: Check for satellite images
    satellite_dir = Path("data/satellite")
    satellite_images = list(satellite_dir.glob("*.png")) + \
                      list(satellite_dir.glob("*.tif")) + \
                      list(satellite_dir.glob("*.tiff")) + \
                      list(satellite_dir.glob("*.jpg")) + \
                      list(satellite_dir.glob("*.jpeg"))
    
    if not satellite_images:
        logger.warning("⚠ No satellite images found in data/satellite/")
        logger.info("The system will still detect AIS anomalies, but won't verify spills.")
        logger.info("You can add satellite images later and re-run.")
        satellite_image_path = None
    else:
        # Use the first satellite image found
        satellite_image_path = str(satellite_images[0])
        logger.info(f"✓ Found satellite image: {satellite_image_path}")
    
    # Step 3: Initialize and run detection system
    logger.info("\n" + "="*60)
    logger.info("STARTING OIL SPILL DETECTION SYSTEM")
    logger.info("="*60 + "\n")
    
    try:
        system = OilSpillDetectionSystem(study_area="mumbai")
        
        # Run detection
        results = system.run(
            ais_file_path=str(ais_file),
            satellite_image_path=satellite_image_path
        )
        
        # Print summary
        logger.info("\n" + "="*60)
        logger.info("DETECTION COMPLETE - SUMMARY")
        logger.info("="*60)
        logger.info(f"✓ AIS Records Processed: {results['ais_records']}")
        logger.info(f"✓ Vessel Anomalies Detected: {results['anomalies']}")
        logger.info(f"✓ Spill Detections: {sum(1 for r in results['detections'] if r['is_spill'])}")
        logger.info(f"✓ Alerts Generated: {results['alerts']}")
        logger.info("\n" + "="*60)
        logger.info("NEXT STEPS:")
        logger.info("1. Start web dashboard: python web/app.py")
        logger.info("2. Open browser: http://localhost:5000")
        logger.info("3. View results in the dashboard")
        logger.info("="*60)
        
    except Exception as e:
        logger.error(f"Error during detection: {e}", exc_info=True)
        logger.info("\nTroubleshooting:")
        logger.info("1. Make sure models are trained: python train_models.py")
        logger.info("2. Check AIS CSV format (columns: mmsi, timestamp, latitude, longitude, sog, cog, heading, draught)")
        logger.info("3. Ensure all dependencies are installed: pip install -r requirements.txt")


if __name__ == "__main__":
    main()
