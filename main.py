"""
Main Orchestration Script
Integrates AIS anomaly detection with satellite-based oil spill verification
"""
import logging
import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
import sys

# Add src to path
sys.path.append(str(Path(__file__).parent))

from src.ais_processor import AISProcessor
from src.anomaly_detector import AnomalyDetector
from src.satellite_processor import SatelliteProcessor
from src.feature_extractor import GLCMFeatureExtractor
from src.spill_classifier import SpillClassifier
from src.database import Database
from src.alert_system import AlertSystem
from config.config import STUDY_AREAS

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class OilSpillDetectionSystem:
    """Main system integrating all components"""
    
    def __init__(self, study_area: str = "mumbai"):
        self.study_area = study_area
        self.area_config = STUDY_AREAS.get(study_area, STUDY_AREAS["mumbai"])
        
        # Initialize components
        self.ais_processor = AISProcessor()
        self.anomaly_detector = AnomalyDetector()
        self.satellite_processor = SatelliteProcessor()
        self.feature_extractor = GLCMFeatureExtractor()
        self.spill_classifier = SpillClassifier()
        self.db = Database()
        self.alert_system = AlertSystem()
        
        # Try loading pre-trained models
        self._load_models()
    
    def _load_models(self):
        """Load pre-trained models if available"""
        logger.info("Attempting to load pre-trained models...")
        
        anomaly_loaded = self.anomaly_detector.load_model()
        spill_loaded = self.spill_classifier.load_model()
        
        if not anomaly_loaded:
            logger.warning("Anomaly detection model not found. Training required.")
        if not spill_loaded:
            logger.warning("Spill classification model not found. Training required.")
    
    def process_ais_data(self, ais_file_path: str = None, ais_data: pd.DataFrame = None):
        """
        Process AIS data and detect anomalies
        
        Args:
            ais_file_path: Path to AIS data file
            ais_data: Pre-loaded AIS DataFrame
            
        Returns:
            Tuple of (processed_df, anomaly_vessels_df)
        """
        logger.info("=" * 60)
        logger.info("STEP 1: Processing AIS Data")
        logger.info("=" * 60)
        
        # Process AIS data
        df, X = self.ais_processor.process(ais_file_path, ais_data)
        
        # Train anomaly detector if not already trained
        if not self.anomaly_detector.is_fitted:
            logger.info("Training anomaly detection model...")
            self.anomaly_detector.train(X)
        
        # Detect anomalies
        df_result, anomaly_vessels = self.anomaly_detector.detect_anomalies(df, X)
        
        # Save anomalies to database
        logger.info("Saving anomalies to database...")
        for _, row in anomaly_vessels.iterrows():
            anomaly_data = {
                "mmsi": str(row["mmsi"]),
                "timestamp": row["timestamp"],
                "latitude": float(row["latitude"]),
                "longitude": float(row["longitude"]),
                "sog": float(row.get("sog", 0)) if pd.notna(row.get("sog")) else None,
                "cog": float(row.get("cog", 0)) if pd.notna(row.get("cog")) else None,
                "heading": float(row.get("heading", 0)) if pd.notna(row.get("heading")) else None,
                "draught": float(row.get("draught", 0)) if pd.notna(row.get("draught")) else None,
                "anomaly_score": float(row["anomaly_score"]),
                "is_anomaly": True
            }
            
            anomaly_id = self.db.save_anomaly(anomaly_data)
            
            # Generate alert
            anomaly_data["anomaly_id"] = anomaly_id
            self.alert_system.generate_anomaly_alert(anomaly_data)
        
        return df_result, anomaly_vessels
    
    def process_satellite_imagery(self, anomaly_vessels: pd.DataFrame, 
                                 satellite_image_path: str = None):
        """
        Process satellite imagery for detected anomalies
        
        Args:
            anomaly_vessels: DataFrame with anomaly vessel locations
            satellite_image_path: Path to satellite image (if available)
            
        Returns:
            List of detection results
        """
        logger.info("=" * 60)
        logger.info("STEP 2: Processing Satellite Imagery")
        logger.info("=" * 60)
        
        if len(anomaly_vessels) == 0:
            logger.info("No anomalies detected, skipping satellite processing")
            return []
        
        detection_results = []
        
        # Group by unique locations (approximate)
        unique_locations = anomaly_vessels.groupby(
            [anomaly_vessels["latitude"].round(2), 
             anomaly_vessels["longitude"].round(2)]
        ).first().reset_index()
        
        logger.info(f"Processing {len(unique_locations)} unique anomaly locations")
        
        for idx, location in unique_locations.iterrows():
            lat, lon = location["latitude"], location["longitude"]
            anomaly_id = location.get("id", idx)
            
            logger.info(f"Processing location ({lat}, {lon})")
            
            # If satellite image provided, process it
            if satellite_image_path and Path(satellite_image_path).exists():
                try:
                    # Extract patches around anomaly location
                    # Note: In real implementation, you'd convert lat/lon to pixel coordinates
                    patches = self.satellite_processor.process_image(
                        satellite_image_path,
                        coordinates=[(lat, lon)]  # Simplified - would need proper conversion
                    )
                    
                    if len(patches) == 0:
                        logger.warning(f"No patches extracted for location ({lat}, {lon})")
                        continue
                    
                    # Extract features
                    features = self.feature_extractor.extract_batch_features(patches)
                    
                    # Classify patches
                    if not self.spill_classifier.is_fitted:
                        logger.warning("Spill classifier not trained. Using random predictions.")
                        predictions = np.random.randint(0, 2, len(patches))
                        probabilities = np.random.rand(len(patches), 2)
                        probabilities = probabilities / probabilities.sum(axis=1, keepdims=True)
                    else:
                        predictions, probabilities, _, _ = self.spill_classifier.classify_patches(
                            features, confidence_threshold=0.7
                        )
                    
                    # Analyze results
                    spill_count = int(np.sum(predictions == 1))
                    no_spill_count = int(np.sum(predictions == 0))
                    spill_ratio = spill_count / len(predictions) if len(predictions) > 0 else 0
                    avg_confidence = float(np.mean(np.max(probabilities, axis=1)))
                    
                    is_spill = spill_ratio > 0.3 and avg_confidence > 0.7
                    
                    # Save detection result
                    detection_data = {
                        "anomaly_id": anomaly_id,
                        "latitude": lat,
                        "longitude": lon,
                        "image_path": satellite_image_path,
                        "patch_count": len(patches),
                        "spill_patches": spill_count,
                        "no_spill_patches": no_spill_count,
                        "confidence_score": avg_confidence,
                        "is_spill": is_spill,
                        "details": f"Spill ratio: {spill_ratio:.2%}, Confidence: {avg_confidence:.2%}"
                    }
                    
                    detection_id = self.db.save_spill_detection(detection_data)
                    detection_data["detection_id"] = detection_id
                    
                    # Generate alert if spill detected
                    if is_spill:
                        self.alert_system.generate_spill_alert(detection_data)
                    
                    detection_results.append(detection_data)
                    
                    logger.info(
                        f"Location ({lat}, {lon}): "
                        f"{spill_count}/{len(patches)} patches classified as spill, "
                        f"confidence: {avg_confidence:.2%}"
                    )
                    
                except Exception as e:
                    logger.error(f"Error processing satellite imagery for ({lat}, {lon}): {e}")
                    continue
            else:
                logger.warning(
                    f"Satellite image not available for location ({lat}, {lon}). "
                    f"Please provide satellite imagery for verification."
                )
        
        return detection_results
    
    def run(self, ais_file_path: str = None, ais_data: pd.DataFrame = None,
           satellite_image_path: str = None):
        """
        Run complete detection pipeline
        
        Args:
            ais_file_path: Path to AIS data file
            ais_data: Pre-loaded AIS DataFrame
            satellite_image_path: Path to satellite image
        """
        logger.info("=" * 60)
        logger.info("OIL SPILL DETECTION SYSTEM")
        logger.info(f"Study Area: {self.area_config['name']}")
        logger.info("=" * 60)
        
        # Step 1: Process AIS data and detect anomalies
        df_result, anomaly_vessels = self.process_ais_data(ais_file_path, ais_data)
        
        # Step 2: Process satellite imagery for anomalies
        detection_results = self.process_satellite_imagery(anomaly_vessels, satellite_image_path)
        
        # Summary
        logger.info("=" * 60)
        logger.info("SUMMARY")
        logger.info("=" * 60)
        logger.info(f"Total AIS records processed: {len(df_result)}")
        logger.info(f"Anomaly records detected: {len(anomaly_vessels)}")
        logger.info(f"Unique anomaly locations: {anomaly_vessels.groupby(['latitude', 'longitude']).size().shape[0]}")
        logger.info(f"Spill detections: {sum(1 for r in detection_results if r['is_spill'])}")
        logger.info(f"Total alerts generated: {len(self.alert_system.get_pending_alerts())}")
        
        return {
            "ais_records": len(df_result),
            "anomalies": len(anomaly_vessels),
            "detections": detection_results,
            "alerts": len(self.alert_system.get_pending_alerts())
        }


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Oil Spill Detection System")
    parser.add_argument("--ais-file", type=str, help="Path to AIS data file")
    parser.add_argument("--satellite-image", type=str, help="Path to satellite image")
    parser.add_argument("--study-area", type=str, default="mumbai", 
                       choices=["mumbai", "gulf_of_mexico"],
                       help="Study area to analyze")
    
    args = parser.parse_args()
    
    # Initialize system
    system = OilSpillDetectionSystem(study_area=args.study_area)
    
    # Run detection
    if args.ais_file:
        results = system.run(
            ais_file_path=args.ais_file,
            satellite_image_path=args.satellite_image
        )
    else:
        logger.error("Please provide AIS data file using --ais-file argument")
        logger.info("Example usage:")
        logger.info("  python main.py --ais-file data/ais/sample.csv --satellite-image data/satellite/image.tif")
        return
    
    logger.info("Detection pipeline completed successfully!")


if __name__ == "__main__":
    main()
