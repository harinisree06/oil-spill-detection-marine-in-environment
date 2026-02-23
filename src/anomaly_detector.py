"""
Anomaly Detection Module using Isolation Forest
Detects vessel anomalies from AIS data
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import pickle
import logging
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from config.config import ANOMALY_CONFIG, MODELS_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AnomalyDetector:
    """Isolation Forest-based anomaly detector for vessel behavior"""
    
    def __init__(self, model_path: str = None):
        self.config = ANOMALY_CONFIG
        self.model = None
        self.scaler = StandardScaler()
        self.is_fitted = False
        self.model_path = model_path or (MODELS_DIR / "isolation_forest_model.pkl")
        
    def train(self, X: np.ndarray, contamination: float = None):
        """
        Train the Isolation Forest model
        
        Args:
            X: Feature matrix (n_samples, n_features)
            contamination: Expected proportion of anomalies (default from config)
        """
        contamination = contamination or self.config["contamination"]
        
        logger.info(f"Training Isolation Forest with {len(X)} samples")
        logger.info(f"Contamination parameter: {contamination}")
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Initialize and train Isolation Forest
        self.model = IsolationForest(
            n_estimators=self.config["n_estimators"],
            contamination=contamination,
            random_state=self.config["random_state"],
            n_jobs=-1
        )
        
        self.model.fit(X_scaled)
        self.is_fitted = True
        
        logger.info("Isolation Forest training completed")
        
        # Save model
        self.save_model()
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Predict anomalies
        
        Args:
            X: Feature matrix (n_samples, n_features)
            
        Returns:
            Array of predictions: -1 for anomaly, 1 for normal
        """
        if not self.is_fitted:
            raise ValueError("Model must be trained before prediction")
        
        # Scale features
        X_scaled = self.scaler.transform(X)
        
        # Predict
        predictions = self.model.predict(X_scaled)
        
        return predictions
    
    def predict_anomaly_scores(self, X: np.ndarray) -> np.ndarray:
        """
        Get anomaly scores (lower scores indicate higher anomaly probability)
        
        Args:
            X: Feature matrix (n_samples, n_features)
            
        Returns:
            Array of anomaly scores
        """
        if not self.is_fitted:
            raise ValueError("Model must be trained before prediction")
        
        # Scale features
        X_scaled = self.scaler.transform(X)
        
        # Get anomaly scores
        scores = self.model.score_samples(X_scaled)
        
        return scores
    
    def detect_anomalies(self, df: pd.DataFrame, X: np.ndarray, 
                        min_samples: int = None) -> pd.DataFrame:
        """
        Detect anomalies and return flagged vessels
        
        Args:
            df: AIS DataFrame with vessel information
            X: Feature matrix
            min_samples: Minimum number of samples per vessel to flag
            
        Returns:
            DataFrame with anomaly flags and scores
        """
        min_samples = min_samples or self.config["min_samples"]
        
        # Predict anomalies
        predictions = self.predict(X)
        scores = self.predict_anomaly_scores(X)
        
        # Add predictions to dataframe
        df_result = df.copy()
        df_result["is_anomaly"] = (predictions == -1)
        df_result["anomaly_score"] = scores
        
        # Filter vessels with minimum samples
        vessel_counts = df_result.groupby("mmsi").size()
        valid_vessels = vessel_counts[vessel_counts >= min_samples].index
        df_result = df_result[df_result["mmsi"].isin(valid_vessels)]
        
        # Get anomaly vessels
        anomaly_vessels = df_result[df_result["is_anomaly"]].copy()
        
        if len(anomaly_vessels) > 0:
            logger.info(f"Detected {len(anomaly_vessels)} anomaly records")
            logger.info(f"Affected vessels: {anomaly_vessels['mmsi'].nunique()}")
        else:
            logger.info("No anomalies detected")
        
        return df_result, anomaly_vessels
    
    def save_model(self):
        """Save the trained model to disk"""
        if self.model is None:
            logger.warning("No model to save")
            return
        
        model_data = {
            "model": self.model,
            "scaler": self.scaler,
            "is_fitted": self.is_fitted,
            "config": self.config
        }
        
        with open(self.model_path, "wb") as f:
            pickle.dump(model_data, f)
        
        logger.info(f"Model saved to {self.model_path}")
    
    def load_model(self):
        """Load a trained model from disk"""
        if not Path(self.model_path).exists():
            logger.warning(f"Model file not found: {self.model_path}")
            return False
        
        try:
            with open(self.model_path, "rb") as f:
                model_data = pickle.load(f)
            
            self.model = model_data["model"]
            self.scaler = model_data["scaler"]
            self.is_fitted = model_data["is_fitted"]
            
            logger.info(f"Model loaded from {self.model_path}")
            return True
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False
