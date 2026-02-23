"""
Oil Spill Classifier Module using SVM
Classifies satellite image patches as spill or no-spill
"""
import numpy as np
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import pickle
import logging
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from config.config import SVM_CONFIG, MODELS_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SpillClassifier:
    """SVM-based classifier for oil spill detection"""
    
    def __init__(self, model_path: str = None):
        self.config = SVM_CONFIG
        self.model = None
        self.scaler = StandardScaler()
        self.is_fitted = False
        self.model_path = model_path or (MODELS_DIR / "svm_spill_classifier.pkl")
        
    def train(self, X: np.ndarray, y: np.ndarray, test_size: float = 0.2):
        """
        Train the SVM classifier
        
        Args:
            X: Feature matrix (n_samples, n_features)
            y: Labels (1 for spill, 0 for no-spill)
            test_size: Proportion of data for testing
        """
        logger.info(f"Training SVM classifier with {len(X)} samples")
        logger.info(f"Class distribution: {np.bincount(y)}")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Initialize and train SVM
        self.model = SVC(
            kernel=self.config["kernel"],
            C=self.config["C"],
            gamma=self.config["gamma"],
            probability=self.config["probability"],
            random_state=self.config["random_state"]
        )
        
        self.model.fit(X_train_scaled, y_train)
        self.is_fitted = True
        
        # Evaluate on test set
        y_pred = self.model.predict(X_test_scaled)
        accuracy = accuracy_score(y_test, y_pred)
        
        logger.info(f"Test accuracy: {accuracy:.4f}")
        logger.info("\nClassification Report:")
        logger.info(classification_report(y_test, y_pred, target_names=["No Spill", "Spill"]))
        
        # Save model
        self.save_model()
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Predict spill/no-spill
        
        Args:
            X: Feature matrix (n_samples, n_features)
            
        Returns:
            Array of predictions (1 for spill, 0 for no-spill)
        """
        if not self.is_fitted:
            raise ValueError("Model must be trained before prediction")
        
        # Scale features
        X_scaled = self.scaler.transform(X)
        
        # Predict
        predictions = self.model.predict(X_scaled)
        
        return predictions
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """
        Get prediction probabilities
        
        Args:
            X: Feature matrix (n_samples, n_features)
            
        Returns:
            Array of probabilities (n_samples, 2) - [no_spill_prob, spill_prob]
        """
        if not self.is_fitted:
            raise ValueError("Model must be trained before prediction")
        
        # Scale features
        X_scaled = self.scaler.transform(X)
        
        # Get probabilities
        probabilities = self.model.predict_proba(X_scaled)
        
        return probabilities
    
    def classify_patches(self, X: np.ndarray, 
                        confidence_threshold: float = 0.7) -> tuple:
        """
        Classify patches with confidence scores
        
        Args:
            X: Feature matrix (n_samples, n_features)
            confidence_threshold: Minimum probability for spill classification
            
        Returns:
            Tuple of (predictions, probabilities, confidence_scores)
        """
        predictions = self.predict(X)
        probabilities = self.predict_proba(X)
        
        # Confidence is the maximum probability
        confidence_scores = np.max(probabilities, axis=1)
        
        # Adjust predictions based on confidence threshold
        spill_probs = probabilities[:, 1]
        high_confidence_predictions = (spill_probs >= confidence_threshold).astype(int)
        
        return predictions, probabilities, confidence_scores, high_confidence_predictions
    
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
