"""
Database Module
Handles data storage and retrieval for the oil spill detection system
"""
from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import logging
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from config.config import DATABASE_CONFIG

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base = declarative_base()


class VesselAnomaly(Base):
    """Table for storing vessel anomaly records"""
    __tablename__ = "vessel_anomalies"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    mmsi = Column(String(20), nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    sog = Column(Float)
    cog = Column(Float)
    heading = Column(Float)
    draught = Column(Float)
    anomaly_score = Column(Float, nullable=False)
    is_anomaly = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class OilSpillDetection(Base):
    """Table for storing oil spill detection results"""
    __tablename__ = "oil_spill_detections"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    anomaly_id = Column(Integer, nullable=False, index=True)  # Reference to vessel_anomaly
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    image_path = Column(String(500))
    patch_count = Column(Integer)
    spill_patches = Column(Integer)
    no_spill_patches = Column(Integer)
    confidence_score = Column(Float, nullable=False)
    is_spill = Column(Boolean, default=False)
    detected_at = Column(DateTime, default=datetime.utcnow)
    details = Column(Text)  # JSON string with additional details


class Alert(Base):
    """Table for storing alerts"""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    detection_id = Column(Integer, nullable=False, index=True)  # Reference to oil_spill_detection
    alert_type = Column(String(50), nullable=False)  # 'anomaly', 'spill', 'critical'
    severity = Column(String(20), default="medium")  # 'low', 'medium', 'high', 'critical'
    message = Column(Text, nullable=False)
    status = Column(String(20), default="pending")  # 'pending', 'sent', 'acknowledged'
    created_at = Column(DateTime, default=datetime.utcnow)
    sent_at = Column(DateTime)


class Database:
    """Database manager class"""
    
    def __init__(self):
        self.config = DATABASE_CONFIG
        self.engine = create_engine(self.config["url"], echo=self.config["echo"])
        self.SessionLocal = sessionmaker(bind=self.engine)
        
        # Create tables
        Base.metadata.create_all(self.engine)
        logger.info("Database initialized")
    
    def get_session(self):
        """Get database session"""
        return self.SessionLocal()
    
    def save_anomaly(self, anomaly_data: dict) -> int:
        """
        Save vessel anomaly record
        
        Args:
            anomaly_data: Dictionary with anomaly information
            
        Returns:
            ID of saved record
        """
        session = self.get_session()
        try:
            anomaly = VesselAnomaly(**anomaly_data)
            session.add(anomaly)
            session.commit()
            anomaly_id = anomaly.id
            logger.info(f"Saved anomaly record: {anomaly_id}")
            return anomaly_id
        except Exception as e:
            session.rollback()
            logger.error(f"Error saving anomaly: {e}")
            raise
        finally:
            session.close()
    
    def save_spill_detection(self, detection_data: dict) -> int:
        """
        Save oil spill detection result
        
        Args:
            detection_data: Dictionary with detection information
            
        Returns:
            ID of saved record
        """
        session = self.get_session()
        try:
            detection = OilSpillDetection(**detection_data)
            session.add(detection)
            session.commit()
            detection_id = detection.id
            logger.info(f"Saved spill detection: {detection_id}")
            return detection_id
        except Exception as e:
            session.rollback()
            logger.error(f"Error saving detection: {e}")
            raise
        finally:
            session.close()
    
    def create_alert(self, alert_data: dict) -> int:
        """
        Create an alert
        
        Args:
            alert_data: Dictionary with alert information
            
        Returns:
            ID of created alert
        """
        session = self.get_session()
        try:
            alert = Alert(**alert_data)
            session.add(alert)
            session.commit()
            alert_id = alert.id
            logger.info(f"Created alert: {alert_id}")
            return alert_id
        except Exception as e:
            session.rollback()
            logger.error(f"Error creating alert: {e}")
            raise
        finally:
            session.close()
    
    def get_recent_anomalies(self, limit: int = 100):
        """Get recent vessel anomalies"""
        session = self.get_session()
        try:
            anomalies = session.query(VesselAnomaly)\
                .order_by(VesselAnomaly.timestamp.desc())\
                .limit(limit)\
                .all()
            return anomalies
        finally:
            session.close()
    
    def get_recent_detections(self, limit: int = 100):
        """Get recent oil spill detections"""
        session = self.get_session()
        try:
            detections = session.query(OilSpillDetection)\
                .order_by(OilSpillDetection.detected_at.desc())\
                .limit(limit)\
                .all()
            return detections
        finally:
            session.close()
    
    def get_pending_alerts(self):
        """Get pending alerts"""
        session = self.get_session()
        try:
            alerts = session.query(Alert)\
                .filter(Alert.status == "pending")\
                .order_by(Alert.created_at.desc())\
                .all()
            return alerts
        finally:
            session.close()
