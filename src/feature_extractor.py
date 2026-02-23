"""
GLCM Feature Extraction Module
Extracts texture features using Gray-Level Co-occurrence Matrix
"""
import numpy as np
from skimage.feature import graycomatrix, graycoprops
from typing import List
import logging
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from config.config import GLCM_CONFIG, SATELLITE_CONFIG

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GLCMFeatureExtractor:
    """Extracts texture features using GLCM for oil spill detection"""
    
    def __init__(self):
        self.config = GLCM_CONFIG
        self.satellite_config = SATELLITE_CONFIG
        self.feature_names = self.config["features"]
        self.distances = self.satellite_config["glcm_distances"]
        self.angles = np.radians(self.satellite_config["glcm_angles"])
        self.gray_levels = self.config["gray_levels"]
        
    def extract_features(self, patch: np.ndarray) -> np.ndarray:
        """
        Extract GLCM features from a single patch
        
        Args:
            patch: Image patch (grayscale)
            
        Returns:
            Feature vector
        """
        # Ensure patch is in correct format
        if patch.dtype != np.uint8:
            patch = (patch / patch.max() * 255).astype(np.uint8)
        
        # Normalize to specified gray levels
        patch_normalized = (patch / 256 * self.gray_levels).astype(np.uint8)
        
        # Calculate GLCM
        glcm = graycomatrix(
            patch_normalized,
            distances=self.distances,
            angles=self.angles,
            levels=self.gray_levels,
            symmetric=True,
            normed=True
        )
        
        # Extract properties
        features = []
        
        for prop_name in self.feature_names:
            prop_values = graycoprops(glcm, prop_name)
            # Average across all distances and angles
            features.append(np.mean(prop_values))
        
        # Calculate entropy manually if requested
        if self.config.get("include_entropy", False):
            # Entropy calculation from GLCM
            # Average GLCM across all distances and angles
            glcm_avg = np.mean(glcm, axis=(2, 3))
            # Normalize
            glcm_sum = np.sum(glcm_avg)
            if glcm_sum > 0:
                glcm_norm = glcm_avg / glcm_sum
                # Calculate entropy: -sum(p * log2(p))
                entropy = -np.sum(glcm_norm * np.log2(glcm_norm + 1e-10))
            else:
                entropy = 0.0
            features.append(entropy)
        
        feature_vector = np.array(features)
        
        return feature_vector
    
    def extract_batch_features(self, patches: List[np.ndarray]) -> np.ndarray:
        """
        Extract features from multiple patches
        
        Args:
            patches: List of image patches
            
        Returns:
            Feature matrix (n_patches, n_features)
        """
        features_list = []
        
        for i, patch in enumerate(patches):
            try:
                features = self.extract_features(patch)
                features_list.append(features)
            except Exception as e:
                logger.warning(f"Error extracting features from patch {i}: {e}")
                # Use zero vector as fallback
                features_list.append(np.zeros(len(self.feature_names)))
        
        feature_matrix = np.array(features_list)
        
        logger.info(f"Extracted features from {len(patches)} patches: {feature_matrix.shape}")
        return feature_matrix
    
    def get_feature_names(self) -> List[str]:
        """Get list of feature names"""
        return self.feature_names.copy()
    
    def extract_advanced_features(self, patch: np.ndarray) -> np.ndarray:
        """
        Extract additional advanced features beyond basic GLCM
        
        Args:
            patch: Image patch
            
        Returns:
            Extended feature vector
        """
        # Basic GLCM features
        basic_features = self.extract_features(patch)
        
        # Additional statistical features
        advanced_features = []
        
        # Mean intensity
        advanced_features.append(np.mean(patch))
        
        # Standard deviation
        advanced_features.append(np.std(patch))
        
        # Skewness
        from scipy import stats
        advanced_features.append(stats.skew(patch.flatten()))
        
        # Kurtosis
        advanced_features.append(stats.kurtosis(patch.flatten()))
        
        # Entropy (from histogram)
        hist, _ = np.histogram(patch.flatten(), bins=256)
        hist = hist / hist.sum()
        entropy = -np.sum(hist * np.log2(hist + 1e-10))
        advanced_features.append(entropy)
        
        # Combine features
        extended_features = np.concatenate([basic_features, np.array(advanced_features)])
        
        return extended_features
