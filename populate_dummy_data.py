"""
Populate Database with Dummy Data for Testing
Creates sample anomalies, detections, and alerts
"""
import sys
from pathlib import Path
from datetime import datetime, timedelta
import numpy as np
import cv2

sys.path.append(str(Path(__file__).parent))

from src.database import Database
from src.alert_system import AlertSystem
from config.config import SATELLITE_DATA_DIR

def create_dummy_satellite_image(image_path: Path, has_spill: bool = False):
    """Create a dummy satellite image"""
    SATELLITE_DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    # Create a SAR-like image
    img = np.random.rand(512, 512) * 255
    
    if has_spill:
        # Add dark spill region (oil appears dark in SAR)
        center_y, center_x = 256, 256
        y, x = np.ogrid[:512, :512]
        mask = (x - center_x)**2 + (y - center_y)**2 < 80**2
        img[mask] = img[mask] * 0.2  # Dark spill region
        
        # Add some texture
        img = cv2.GaussianBlur(img.astype(np.uint8), (5, 5), 0)
    else:
        # Normal SAR texture
        img = cv2.GaussianBlur(img.astype(np.uint8), (3, 3), 0)
    
    cv2.imwrite(str(image_path), img)
    return str(image_path)

def populate_dummy_data():
    """Populate database with dummy data"""
    db = Database()
    alert_system = AlertSystem()
    
    print("="*60)
    print("Creating Dummy Data...")
    print("="*60)
    
    # Study area: Mumbai coast
    base_lat, base_lon = 19.0760, 72.8777
    
    # Create dummy anomalies
    print("\n1. Creating vessel anomalies...")
    anomaly_ids = []
    for i in range(15):
        lat = base_lat + np.random.uniform(-0.5, 0.5)
        lon = base_lon + np.random.uniform(-0.5, 0.5)
        
        anomaly_data = {
            "mmsi": f"{np.random.randint(100000000, 999999999)}",
            "timestamp": datetime.now() - timedelta(hours=np.random.randint(0, 24)),
            "latitude": float(lat),
            "longitude": float(lon),
            "sog": float(np.random.uniform(0, 20)),
            "cog": float(np.random.uniform(0, 360)),
            "heading": float(np.random.uniform(0, 360)),
            "draught": float(np.random.uniform(5, 15)),
            "anomaly_score": float(np.random.uniform(-0.8, -0.1)),
            "is_anomaly": True
        }
        
        anomaly_id = db.save_anomaly(anomaly_data)
        anomaly_ids.append(anomaly_id)
        
        # Create alert
        anomaly_data["anomaly_id"] = anomaly_id
        alert_system.generate_anomaly_alert(anomaly_data)
    
    print(f"   ✓ Created {len(anomaly_ids)} anomalies")
    
    # Create dummy detections with images
    print("\n2. Creating oil spill detections...")
    detection_count = 0
    spill_count = 0
    
    for i, anomaly_id in enumerate(anomaly_ids[:10]):  # Use first 10 anomalies
        lat = base_lat + np.random.uniform(-0.3, 0.3)
        lon = base_lon + np.random.uniform(-0.3, 0.3)
        
        # Some detections have spills, some don't
        has_spill = i < 3  # First 3 have spills
        
        # Create dummy satellite image
        image_filename = f"dummy_detection_{i+1}.png"
        image_path = SATELLITE_DATA_DIR / image_filename
        create_dummy_satellite_image(image_path, has_spill=has_spill)
        
        # Detection data
        patch_count = np.random.randint(20, 50)
        if has_spill:
            spill_patches = np.random.randint(int(patch_count * 0.3), int(patch_count * 0.7))
            confidence = np.random.uniform(0.75, 0.95)
            spill_count += 1
        else:
            spill_patches = np.random.randint(0, int(patch_count * 0.1))
            confidence = np.random.uniform(0.3, 0.6)
        
        detection_data = {
            "anomaly_id": anomaly_id,
            "latitude": float(lat),
            "longitude": float(lon),
            "image_path": str(image_path),
            "patch_count": patch_count,
            "spill_patches": spill_patches,
            "no_spill_patches": patch_count - spill_patches,
            "confidence_score": float(confidence),
            "is_spill": has_spill,
            "details": f"Spill ratio: {spill_patches/patch_count:.2%}, Confidence: {confidence:.2%}"
        }
        
        detection_id = db.save_spill_detection(detection_data)
        detection_count += 1
        
        # Create alert if spill detected
        if has_spill:
            detection_data["detection_id"] = detection_id
            alert_system.generate_spill_alert(detection_data)
    
    print(f"   ✓ Created {detection_count} detections")
    print(f"   ✓ {spill_count} confirmed spills")
    print(f"   ✓ Created {detection_count} satellite images")
    
    # Summary
    print("\n" + "="*60)
    print("DUMMY DATA CREATED SUCCESSFULLY!")
    print("="*60)
    print(f"✓ Vessel Anomalies: {len(anomaly_ids)}")
    print(f"✓ Oil Spill Detections: {detection_count}")
    print(f"✓ Confirmed Spills: {spill_count}")
    print(f"✓ Satellite Images: {detection_count}")
    print(f"✓ Alerts Generated: {len(alert_system.get_pending_alerts())}")
    print("="*60)
    print("\n💡 Refresh your dashboard to see the data!")
    print("   URL: http://localhost:5000")

if __name__ == "__main__":
    populate_dummy_data()
