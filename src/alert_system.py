"""
Alert System Module
Handles alert generation and notification
"""
import logging
from datetime import datetime
from typing import Dict, Optional
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from config.config import ALERT_CONFIG
from src.database import Database

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AlertSystem:
    """Manages alert generation and notifications"""
    
    def __init__(self):
        self.config = ALERT_CONFIG
        self.db = Database()
        self.enabled = self.config["enabled"]
        
    def generate_anomaly_alert(self, anomaly_data: Dict) -> Optional[int]:
        """
        Generate alert for vessel anomaly
        
        Args:
            anomaly_data: Dictionary with anomaly information
            
        Returns:
            Alert ID if created, None otherwise
        """
        if not self.enabled:
            return None
        
        message = (
            f"Vessel anomaly detected: MMSI {anomaly_data.get('mmsi')} "
            f"at coordinates ({anomaly_data.get('latitude')}, {anomaly_data.get('longitude')}) "
            f"at {anomaly_data.get('timestamp')}. "
            f"Anomaly score: {anomaly_data.get('anomaly_score', 0):.3f}"
        )
        
        alert_data = {
            "detection_id": anomaly_data.get("anomaly_id", 0),
            "alert_type": "anomaly",
            "severity": self._determine_severity(anomaly_data.get("anomaly_score", 0)),
            "message": message,
            "status": "pending"
        }
        
        alert_id = self.db.create_alert(alert_data)
        logger.info(f"Generated anomaly alert: {alert_id}")
        
        return alert_id
    
    def generate_spill_alert(self, detection_data: Dict) -> Optional[int]:
        """
        Generate alert for confirmed oil spill
        
        Args:
            detection_data: Dictionary with detection information
            
        Returns:
            Alert ID if created, None otherwise
        """
        if not self.enabled:
            return None
        
        confidence = detection_data.get("confidence_score", 0)
        
        if confidence < self.config["min_confidence"]:
            logger.info(f"Confidence {confidence} below threshold, skipping alert")
            return None
        
        message = (
            f"OIL SPILL DETECTED: Confirmed spill at coordinates "
            f"({detection_data.get('latitude')}, {detection_data.get('longitude')}) "
            f"with confidence {confidence:.2%}. "
            f"Detected {detection_data.get('spill_patches', 0)} spill patches out of "
            f"{detection_data.get('patch_count', 0)} total patches analyzed. "
            f"Immediate action required!"
        )
        
        alert_data = {
            "detection_id": detection_data.get("detection_id", 0),
            "alert_type": "spill",
            "severity": "critical" if confidence > 0.9 else "high",
            "message": message,
            "status": "pending"
        }
        
        alert_id = self.db.create_alert(alert_data)
        logger.warning(f"Generated spill alert: {alert_id}")
        
        # Send notification if configured
        self._send_notification(alert_data)
        
        return alert_id
    
    def _determine_severity(self, anomaly_score: float) -> str:
        """
        Determine alert severity based on anomaly score
        
        Args:
            anomaly_score: Anomaly score (lower = more anomalous)
            
        Returns:
            Severity level string
        """
        if anomaly_score < -0.5:
            return "high"
        elif anomaly_score < -0.2:
            return "medium"
        else:
            return "low"
    
    def _send_notification(self, alert_data: Dict):
        """
        Send notification via configured channels
        
        Args:
            alert_data: Alert information dictionary
        """
        # Email notification (if enabled)
        if self.config.get("email_enabled"):
            self._send_email(alert_data)
        
        # Webhook notification (if configured)
        webhook_url = self.config.get("webhook_url")
        if webhook_url:
            self._send_webhook(alert_data, webhook_url)
        
        logger.info(f"Notification sent for alert {alert_data.get('id', 'unknown')}")
    
    def _send_email(self, alert_data: Dict):
        """Send email notification (placeholder)"""
        # Implement email sending logic here
        logger.info(f"Email notification would be sent: {alert_data['message']}")
    
    def _send_webhook(self, alert_data: Dict, webhook_url: str):
        """Send webhook notification (placeholder)"""
        import requests
        try:
            response = requests.post(webhook_url, json=alert_data, timeout=5)
            response.raise_for_status()
            logger.info(f"Webhook notification sent successfully")
        except Exception as e:
            logger.error(f"Error sending webhook: {e}")
    
    def get_pending_alerts(self):
        """Get all pending alerts"""
        return self.db.get_pending_alerts()
    
    def mark_alert_sent(self, alert_id: int):
        """Mark alert as sent"""
        session = self.db.get_session()
        try:
            alert = session.query(self.db.Alert).filter_by(id=alert_id).first()
            if alert:
                alert.status = "sent"
                alert.sent_at = datetime.utcnow()
                session.commit()
        except Exception as e:
            logger.error(f"Error marking alert as sent: {e}")
            session.rollback()
        finally:
            session.close()
