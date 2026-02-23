"""
Flask Web Application for Oil Spill Detection System
Provides web interface for monitoring and alerts
"""
from flask import Flask, render_template, jsonify, request, send_file
from flask_cors import CORS
import sys
from pathlib import Path
import os
import cv2
import numpy as np
from datetime import datetime

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from src.database import Database, OilSpillDetection, VesselAnomaly
from src.alert_system import AlertSystem
from src.image_comparator import ImageComparator
from src.ship_lookup import ShipLookup
from config.config import WEB_CONFIG, SATELLITE_DATA_DIR, NO_SPILL_DATASET_DIR

app = Flask(__name__)
CORS(app)

# Initialize components
db = Database()
alert_system = AlertSystem()
image_comparator = ImageComparator()
ship_lookup = ShipLookup()


@app.route("/")
def index():
    """Main dashboard page"""
    return render_template("index.html")


@app.route("/api/anomalies")
def get_anomalies():
    """Get recent vessel anomalies"""
    limit = request.args.get("limit", 100, type=int)
    anomalies = db.get_recent_anomalies(limit=limit)
    
    result = []
    for anomaly in anomalies:
        result.append({
            "id": anomaly.id,
            "mmsi": anomaly.mmsi,
            "timestamp": anomaly.timestamp.isoformat() if anomaly.timestamp else None,
            "latitude": anomaly.latitude,
            "longitude": anomaly.longitude,
            "sog": anomaly.sog,
            "cog": anomaly.cog,
            "heading": anomaly.heading,
            "anomaly_score": anomaly.anomaly_score,
            "is_anomaly": anomaly.is_anomaly
        })
    
    return jsonify(result)


@app.route("/api/detections")
def get_detections():
    """Get recent oil spill detections"""
    limit = request.args.get("limit", 100, type=int)
    detections = db.get_recent_detections(limit=limit)
    
    result = []
    for detection in detections:
        result.append({
            "id": detection.id,
            "anomaly_id": detection.anomaly_id,
            "latitude": detection.latitude,
            "longitude": detection.longitude,
            "image_path": detection.image_path,
            "patch_count": detection.patch_count,
            "spill_patches": detection.spill_patches,
            "no_spill_patches": detection.no_spill_patches,
            "confidence_score": detection.confidence_score,
            "is_spill": detection.is_spill,
            "detected_at": detection.detected_at.isoformat() if detection.detected_at else None,
            "details": detection.details
        })
    
    return jsonify(result)


@app.route("/api/alerts")
def get_alerts():
    """Get pending alerts"""
    alerts = alert_system.get_pending_alerts()
    
    result = []
    for alert in alerts:
        result.append({
            "id": alert.id,
            "detection_id": alert.detection_id,
            "alert_type": alert.alert_type,
            "severity": alert.severity,
            "message": alert.message,
            "status": alert.status,
            "created_at": alert.created_at.isoformat() if alert.created_at else None
        })
    
    return jsonify(result)


@app.route("/api/stats")
def get_stats():
    """Get system statistics"""
    anomalies = db.get_recent_anomalies(limit=1000)
    detections = db.get_recent_detections(limit=1000)
    alerts = alert_system.get_pending_alerts()
    
    stats = {
        "total_anomalies": len(anomalies),
        "total_detections": len(detections),
        "confirmed_spills": sum(1 for d in detections if d.is_spill),
        "pending_alerts": len(alerts),
        "unique_vessels": len(set(a.mmsi for a in anomalies))
    }
    
    return jsonify(stats)


@app.route("/api/map-data")
def get_map_data():
    """Get data for map visualization"""
    anomalies = db.get_recent_anomalies(limit=500)
    detections = db.get_recent_detections(limit=500)
    
    map_data = {
        "anomalies": [
            {
                "id": a.id,
                "lat": a.latitude,
                "lon": a.longitude,
                "mmsi": a.mmsi,
                "score": a.anomaly_score,
                "timestamp": a.timestamp.isoformat() if a.timestamp else None
            }
            for a in anomalies
        ],
        "detections": [
            {
                "id": d.id,
                "lat": d.latitude,
                "lon": d.longitude,
                "is_spill": d.is_spill,
                "confidence": d.confidence_score,
                "image_path": d.image_path,
                "timestamp": d.detected_at.isoformat() if d.detected_at else None,
                "details": d.details
            }
            for d in detections
        ]
    }
    
    return jsonify(map_data)


@app.route("/api/image/<int:detection_id>")
def get_detection_image(detection_id):
    """Get satellite image for a detection"""
    detection = db.get_session().query(OilSpillDetection).filter_by(id=detection_id).first()
    
    if not detection or not detection.image_path:
        return jsonify({"error": "Image not found"}), 404
    
    image_path = Path(detection.image_path)
    
    # If path is relative, make it absolute
    if not image_path.is_absolute():
        image_path = Path(__file__).parent.parent / image_path
    
    if not image_path.exists():
        return jsonify({"error": "Image file not found"}), 404
    
    return send_file(str(image_path), mimetype='image/png')


@app.route("/api/detection/<int:detection_id>")
def get_detection_details(detection_id):
    """Get full details of a detection"""
    detection = db.get_session().query(OilSpillDetection).filter_by(id=detection_id).first()
    
    if not detection:
        return jsonify({"error": "Detection not found"}), 404
    
    return jsonify({
        "id": detection.id,
        "latitude": detection.latitude,
        "longitude": detection.longitude,
        "image_path": detection.image_path,
        "patch_count": detection.patch_count,
        "spill_patches": detection.spill_patches,
        "no_spill_patches": detection.no_spill_patches,
        "confidence_score": detection.confidence_score,
        "is_spill": detection.is_spill,
        "detected_at": detection.detected_at.isoformat() if detection.detected_at else None,
        "details": detection.details
    })


def _get_dataset_images(include_no_spill_subdir=True):
    """Get list of image paths from satellite dataset. Returns (all_images, no_spill_images)."""
    exts = ("*.png", "*.jpg", "*.jpeg", "*.tif", "*.tiff")
    all_images = []
    for ext in exts:
        all_images.extend(SATELLITE_DATA_DIR.glob(ext))
    all_images = [str(p) for p in all_images if p.is_file()]
    
    no_spill_images = []
    if include_no_spill_subdir and NO_SPILL_DATASET_DIR.exists():
        for ext in exts:
            no_spill_images.extend(NO_SPILL_DATASET_DIR.glob(ext))
        no_spill_images = [str(p) for p in no_spill_images if p.is_file()]
    
    return all_images, no_spill_images


@app.route("/api/detection/<int:detection_id>/simulate-compare")
def simulate_compare(detection_id):
    """
    Simulate: for this vessel/detection, randomly pick an image from dataset (simulated satellite capture),
    compare with no-spill reference from dataset, run spill detection. Used when clicking 'View Image & Compare'.
    """
    import base64
    import random
    
    try:
        session = db.get_session()
        detection = session.query(OilSpillDetection).filter_by(id=detection_id).first()
        if not detection:
            return jsonify({"error": "Detection not found"}), 404
        
        all_images, no_spill_images = _get_dataset_images()
        
        if not all_images:
            return jsonify({
                "error": "No images in dataset. Add images to data/satellite/ (and optional data/satellite/no_spill/ for reference)."
            }), 400
        
        # Simulated "satellite capture" at this vessel location: random image from full dataset
        simulated_capture_path = random.choice(all_images)
        
        # Reference: prefer no-spill dataset; otherwise use another random image from dataset (different from capture)
        if no_spill_images:
            reference_path = random.choice(no_spill_images)
        else:
            others = [p for p in all_images if p != simulated_capture_path]
            reference_path = random.choice(others) if others else simulated_capture_path  # same as capture if only one image
        
        # Compare images
        comparison_result = image_comparator.compare_images(reference_path, simulated_capture_path)
        
        # Run spill classifier on simulated capture (optional)
        spill_verdict = None
        try:
            from src.satellite_processor import SatelliteProcessor
            from src.feature_extractor import GLCMFeatureExtractor
            from src.spill_classifier import SpillClassifier
            processor = SatelliteProcessor()
            patches = processor.process_image(simulated_capture_path)
            if patches:
                feature_extractor = GLCMFeatureExtractor()
                features = feature_extractor.extract_batch_features(patches)
                classifier = SpillClassifier()
                if classifier.load_model():
                    predictions, probabilities, _, _ = classifier.classify_patches(features, confidence_threshold=0.7)
                    spill_count = int(np.sum(predictions == 1))
                    confidence = float(np.mean(np.max(probabilities, axis=1)))
                    is_spill = bool(spill_count / len(predictions) > 0.3 and confidence > 0.7)
                    spill_verdict = {"is_spill": is_spill, "confidence": float(confidence), "spill_patches": int(spill_count), "total_patches": int(len(patches))}
        except Exception:
            spill_det = comparison_result.get("spill_detected", False)
            spill_verdict = {"is_spill": bool(spill_det), "confidence": 0.5, "spill_patches": 0, "total_patches": 0}
        
        # Encode images for response
        def path_to_base64(path):
            img = cv2.imread(path)
            if img is None:
                return None
            _, buf = cv2.imencode('.png', img)
            return base64.b64encode(buf).decode('utf-8')
        
        comparison_img = comparison_result.get("comparison_image")
        comparison_b64 = None
        if comparison_img is not None:
            _, buf = cv2.imencode('.png', comparison_img)
            comparison_b64 = base64.b64encode(buf).decode('utf-8')
        
        # Ensure all values are JSON-serializable (no numpy bool_/int64 etc.)
        spill_regions = comparison_result.get("spill_regions", {})
        regions_list = spill_regions.get("regions", [])
        regions_serializable = []
        for r in regions_list:
            try:
                regions_serializable.append({"area": int(r.get("area", 0)), "bbox": [int(x) for x in r.get("bbox", [])], "center": [int(x) for x in r.get("center", [])]})
            except (TypeError, ValueError):
                pass
        spill_regions_serializable = {
            "region_count": int(spill_regions.get("region_count", 0)),
            "total_area": int(spill_regions.get("total_area", 0)),
            "regions": regions_serializable
        }
        return jsonify({
            "success": True,
            "detection_id": int(detection_id),
            "latitude": float(detection.latitude),
            "longitude": float(detection.longitude),
            "simulated_image_base64": path_to_base64(simulated_capture_path),
            "reference_image_base64": path_to_base64(reference_path),
            "comparison_image_base64": comparison_b64,
            "similarity": float(comparison_result["similarity"]),
            "mean_difference": float(comparison_result["mean_difference"]),
            "has_changes": bool(comparison_result["has_changes"]),
            "spill_detected_comparison": bool(comparison_result.get("spill_detected", False)),
            "spill_regions": spill_regions_serializable,
            "spill_verdict": spill_verdict,
        })
    except Exception as e:
        import traceback
        return jsonify({"error": str(e), "traceback": traceback.format_exc()}), 500


@app.route("/api/detect-image", methods=["POST"])
def detect_image():
    """Detect oil spill in uploaded image"""
    try:
        import numpy as np
        from src.satellite_processor import SatelliteProcessor
        from src.feature_extractor import GLCMFeatureExtractor
        from src.spill_classifier import SpillClassifier
        
        if 'image' not in request.files:
            return jsonify({"error": "No image file"}), 400
        
        file = request.files['image']
        lat = request.form.get('latitude', type=float)
        lon = request.form.get('longitude', type=float)
        
        if not file or not lat or not lon:
            return jsonify({"error": "Missing required data"}), 400
        
        # Save uploaded file temporarily
        SATELLITE_DATA_DIR.mkdir(parents=True, exist_ok=True)
        temp_path = SATELLITE_DATA_DIR / f"uploaded_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
        file.save(str(temp_path))
        
        # Process image
        processor = SatelliteProcessor()
        patches = processor.process_image(str(temp_path))
        
        # Extract features
        feature_extractor = GLCMFeatureExtractor()
        features = feature_extractor.extract_batch_features(patches)
        
        # Classify
        classifier = SpillClassifier()
        if classifier.load_model():
            predictions, probabilities, _, _ = classifier.classify_patches(features, confidence_threshold=0.7)
            spill_count = int(np.sum(predictions == 1))
            confidence = float(np.mean(np.max(probabilities, axis=1)))
            is_spill = spill_count / len(predictions) > 0.3 and confidence > 0.7
        else:
            # Fallback if model not loaded
            spill_count = len(patches) // 3
            confidence = 0.65
            is_spill = False
        
        # Save detection
        detection_data = {
            "anomaly_id": 0,
            "latitude": lat,
            "longitude": lon,
            "image_path": str(temp_path),
            "patch_count": len(patches),
            "spill_patches": spill_count,
            "no_spill_patches": len(patches) - spill_count,
            "confidence_score": confidence,
            "is_spill": is_spill,
            "details": f"Uploaded image analysis"
        }
        
        detection_id = db.save_spill_detection(detection_data)
        
        if is_spill:
            detection_data["detection_id"] = detection_id
            alert_system.generate_spill_alert(detection_data)
        
        return jsonify({
            "success": True,
            "detection_id": detection_id,
            "is_spill": is_spill,
            "confidence": confidence,
            "spill_patches": spill_count,
            "total_patches": len(patches)
        })
        
    except Exception as e:
        import traceback
        return jsonify({"error": str(e), "traceback": traceback.format_exc()}), 500


@app.route("/api/compare-images", methods=["POST"])
def compare_images():
    """Compare two uploaded images"""
    try:
        if 'image1' not in request.files or 'image2' not in request.files:
            return jsonify({"error": "Both images required"}), 400
        
        file1 = request.files['image1']
        file2 = request.files['image2']
        
        # Save uploaded files temporarily
        SATELLITE_DATA_DIR.mkdir(parents=True, exist_ok=True)
        temp_path1 = SATELLITE_DATA_DIR / f"compare1_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file1.filename}"
        temp_path2 = SATELLITE_DATA_DIR / f"compare2_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file2.filename}"
        
        file1.save(str(temp_path1))
        file2.save(str(temp_path2))
        
        # Compare images
        comparison_result = image_comparator.compare_images(str(temp_path1), str(temp_path2))
        
        # Save comparison visualization
        comparison_img_path = SATELLITE_DATA_DIR / f"comparison_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        image_comparator.save_comparison_image(comparison_result["comparison_image"], str(comparison_img_path))
        
        # Convert numpy array to base64 for JSON response
        import base64
        _, buffer = cv2.imencode('.png', comparison_result["comparison_image"])
        comparison_base64 = base64.b64encode(buffer).decode('utf-8')
        
        return jsonify({
            "success": True,
            "similarity": comparison_result["similarity"],
            "mean_difference": comparison_result["mean_difference"],
            "has_changes": comparison_result["has_changes"],
            "spill_detected": comparison_result["spill_detected"],
            "spill_regions": comparison_result["spill_regions"],
            "comparison_image_path": str(comparison_img_path),
            "comparison_image_base64": comparison_base64
        })
        
    except Exception as e:
        import traceback
        return jsonify({"error": str(e), "traceback": traceback.format_exc()}), 500


@app.route("/api/ship-lookup/<imo>")
def lookup_ship(imo):
    """Lookup ship details by IMO number"""
    try:
        ship_data = ship_lookup.lookup_by_imo(imo)
        return jsonify({
            "success": True,
            "ship": ship_data
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/ship-lookup-mmsi/<mmsi>")
def lookup_ship_mmsi(mmsi):
    """Lookup ship details by MMSI number"""
    try:
        ship_data = ship_lookup.lookup_by_mmsi(mmsi)
        return jsonify({
            "success": True,
            "ship": ship_data
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/comparison-image/<path:filename>")
def get_comparison_image(filename):
    """Get comparison image file"""
    image_path = SATELLITE_DATA_DIR / filename
    if image_path.exists():
        return send_file(str(image_path), mimetype='image/png')
    return jsonify({"error": "Image not found"}), 404


if __name__ == "__main__":
    app.run(
        host=WEB_CONFIG["host"],
        port=WEB_CONFIG["port"],
        debug=WEB_CONFIG["debug"]
    )
