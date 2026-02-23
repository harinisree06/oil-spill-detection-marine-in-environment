"""
AIS Data Processor Module
Handles ingestion, preprocessing, and feature extraction from AIS data
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from config.config import AIS_CONFIG

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AISProcessor:
    """Processes AIS data for anomaly detection"""
    
    def __init__(self):
        self.config = AIS_CONFIG
        self.features = self.config["features"]
        
    def load_ais_data(self, file_path: str = None, data: pd.DataFrame = None) -> pd.DataFrame:
        """
        Load AIS data from file or DataFrame
        
        Args:
            file_path: Path to CSV file containing AIS data
            data: Pre-loaded DataFrame
            
        Returns:
            DataFrame with AIS data
        """
        if data is not None:
            df = data.copy()
        elif file_path:
            try:
                df = pd.read_csv(file_path)
                logger.info(f"Loaded AIS data from {file_path}: {len(df)} records")
            except Exception as e:
                logger.error(f"Error loading AIS data: {e}")
                raise
        else:
            raise ValueError("Either file_path or data must be provided")
        
        return df
    
    def validate_ais_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Validate and clean AIS data
        
        Args:
            df: Raw AIS DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        # Required columns
        required_cols = ["mmsi", "latitude", "longitude", "timestamp"]
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            raise ValueError(f"Missing required columns: {missing_cols}")
        
        # Remove duplicates
        df = df.drop_duplicates(subset=["mmsi", "timestamp"], keep="last")
        
        # Remove invalid coordinates
        df = df[
            (df["latitude"] >= -90) & (df["latitude"] <= 90) &
            (df["longitude"] >= -180) & (df["longitude"] <= 180)
        ]
        
        # Remove invalid speeds (SOG typically 0-50 knots)
        if "sog" in df.columns:
            df = df[(df["sog"] >= 0) & (df["sog"] <= 50)]
        
        # Remove invalid course (COG typically 0-360 degrees)
        if "cog" in df.columns:
            df = df[(df["cog"] >= 0) & (df["cog"] < 360)]
        
        # Remove invalid heading (0-360 degrees)
        if "heading" in df.columns:
            df = df[(df["heading"] >= 0) & (df["heading"] < 360)]
        
        # Convert timestamp to datetime if string
        if df["timestamp"].dtype == "object":
            df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        
        # Remove rows with invalid timestamps
        df = df.dropna(subset=["timestamp"])
        
        logger.info(f"Validated AIS data: {len(df)} valid records")
        return df
    
    def calculate_derived_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate derived features for anomaly detection
        
        Args:
            df: AIS DataFrame
            
        Returns:
            DataFrame with additional derived features
        """
        df = df.copy()
        df = df.sort_values(["mmsi", "timestamp"])
        
        # Group by vessel (MMSI)
        grouped = df.groupby("mmsi")
        
        # Calculate speed change
        df["speed_change"] = grouped["sog"].diff().abs()
        
        # Calculate course change
        if "cog" in df.columns:
            df["course_change"] = grouped["cog"].apply(
                lambda x: pd.Series(x).diff().abs().apply(
                    lambda y: min(y, 360 - y) if not pd.isna(y) else y
                )
            ).values
        
        # Calculate heading change
        if "heading" in df.columns:
            df["heading_change"] = grouped["heading"].apply(
                lambda x: pd.Series(x).diff().abs().apply(
                    lambda y: min(y, 360 - y) if not pd.isna(y) else y
                )
            ).values
        
        # Calculate time difference
        df["time_diff"] = grouped["timestamp"].diff().dt.total_seconds()
        
        # Calculate distance traveled (Haversine formula approximation)
        df["distance"] = grouped.apply(
            lambda g: self._calculate_distance(
                g["latitude"].shift(1), g["longitude"].shift(1),
                g["latitude"], g["longitude"]
            )
        ).values
        
        # Calculate acceleration (speed change / time)
        df["acceleration"] = df["speed_change"] / (df["time_diff"] + 1e-6)
        
        # Calculate angular velocity (course change / time)
        if "cog" in df.columns:
            df["angular_velocity"] = df["course_change"] / (df["time_diff"] + 1e-6)
        
        # Fill NaN values with 0 for first records of each vessel
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        df[numeric_cols] = df[numeric_cols].fillna(0)
        
        return df
    
    def _calculate_distance(self, lat1: pd.Series, lon1: pd.Series, 
                           lat2: pd.Series, lon2: pd.Series) -> pd.Series:
        """
        Calculate approximate distance between two points (Haversine formula)
        
        Returns distance in nautical miles
        """
        R = 3440  # Earth radius in nautical miles
        
        lat1_rad = np.radians(lat1)
        lat2_rad = np.radians(lat2)
        dlat = np.radians(lat2 - lat1)
        dlon = np.radians(lon2 - lon1)
        
        a = (np.sin(dlat / 2) ** 2 + 
             np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(dlon / 2) ** 2)
        c = 2 * np.arcsin(np.sqrt(a))
        distance = R * c
        
        return distance.fillna(0)
    
    def prepare_features(self, df: pd.DataFrame) -> np.ndarray:
        """
        Prepare feature matrix for anomaly detection
        
        Args:
            df: Processed AIS DataFrame
            
        Returns:
            Feature matrix (n_samples, n_features)
        """
        feature_cols = []
        
        # Basic features
        if "sog" in df.columns:
            feature_cols.append("sog")
        if "cog" in df.columns:
            feature_cols.append("cog")
        if "heading" in df.columns:
            feature_cols.append("heading")
        if "draught" in df.columns:
            feature_cols.append("draught")
        
        # Derived features
        if "speed_change" in df.columns:
            feature_cols.append("speed_change")
        if "course_change" in df.columns:
            feature_cols.append("course_change")
        if "heading_change" in df.columns:
            feature_cols.append("heading_change")
        if "acceleration" in df.columns:
            feature_cols.append("acceleration")
        if "angular_velocity" in df.columns:
            feature_cols.append("angular_velocity")
        
        # Select and normalize features
        X = df[feature_cols].values
        
        # Replace inf and NaN with 0
        X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)
        
        logger.info(f"Prepared feature matrix: {X.shape}")
        return X
    
    def process(self, file_path: str = None, data: pd.DataFrame = None) -> tuple:
        """
        Complete processing pipeline
        
        Args:
            file_path: Path to AIS data file
            data: Pre-loaded DataFrame
            
        Returns:
            Tuple of (processed DataFrame, feature matrix)
        """
        # Load data
        df = self.load_ais_data(file_path, data)
        
        # Validate and clean
        df = self.validate_ais_data(df)
        
        # Calculate derived features
        df = self.calculate_derived_features(df)
        
        # Prepare feature matrix
        X = self.prepare_features(df)
        
        return df, X
