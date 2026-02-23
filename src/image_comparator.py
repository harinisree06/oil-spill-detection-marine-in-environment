"""
Image Comparison Module
Compares satellite images for oil spill detection
"""
import cv2
import numpy as np
from pathlib import Path
from typing import Tuple, Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ImageComparator:
    """Compare satellite images for oil spill detection"""
    
    def __init__(self):
        pass
    
    def load_images(self, image1_path: str, image2_path: str) -> Tuple[np.ndarray, np.ndarray]:
        """Load two images for comparison"""
        img1 = cv2.imread(image1_path, cv2.IMREAD_GRAYSCALE)
        img2 = cv2.imread(image2_path, cv2.IMREAD_GRAYSCALE)
        
        if img1 is None or img2 is None:
            raise ValueError("Could not load one or both images")
        
        return img1, img2
    
    def resize_to_match(self, img1: np.ndarray, img2: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Resize images to match dimensions"""
        h1, w1 = img1.shape
        h2, w2 = img2.shape
        
        # Use the smaller dimensions
        target_h = min(h1, h2)
        target_w = min(w1, w2)
        
        img1_resized = cv2.resize(img1, (target_w, target_h))
        img2_resized = cv2.resize(img2, (target_w, target_h))
        
        return img1_resized, img2_resized
    
    def compute_difference(self, img1: np.ndarray, img2: np.ndarray) -> np.ndarray:
        """Compute absolute difference between images"""
        img1_norm = img1.astype(np.float32)
        img2_norm = img2.astype(np.float32)
        
        diff = np.abs(img1_norm - img2_norm)
        diff_normalized = (diff / diff.max() * 255).astype(np.uint8) if diff.max() > 0 else diff.astype(np.uint8)
        
        return diff_normalized
    
    def detect_spill_regions(self, diff_image: np.ndarray, threshold: int = 50) -> Dict:
        """Detect potential spill regions in difference image"""
        # Threshold the difference
        _, binary = cv2.threshold(diff_image, threshold, 255, cv2.THRESH_BINARY)
        
        # Find contours
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        spill_regions = []
        total_spill_area = 0
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 100:  # Filter small noise
                x, y, w, h = cv2.boundingRect(contour)
                spill_regions.append({
                    "area": int(area),
                    "bbox": [int(x), int(y), int(w), int(h)],
                    "center": [int(x + w/2), int(y + h/2)]
                })
                total_spill_area += area
        
        return {
            "regions": spill_regions,
            "total_area": int(total_spill_area),
            "region_count": len(spill_regions)
        }
    
    def compare_images(self, image1_path: str, image2_path: str) -> Dict:
        """
        Compare two images and return analysis
        
        Returns:
            Dictionary with comparison results
        """
        try:
            # Load images
            img1, img2 = self.load_images(image1_path, image2_path)
            
            # Resize to match
            img1_resized, img2_resized = self.resize_to_match(img1, img2)
            
            # Compute difference
            diff_image = self.compute_difference(img1_resized, img2_resized)
            
            # Detect spill regions
            spill_analysis = self.detect_spill_regions(diff_image)
            
            # Compute similarity metrics
            hist1 = cv2.calcHist([img1_resized], [0], None, [256], [0, 256])
            hist2 = cv2.calcHist([img2_resized], [0], None, [256], [0, 256])
            correlation = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)
            
            # Mean difference
            mean_diff = np.mean(diff_image)
            
            # Create side-by-side comparison image
            comparison_img = self.create_comparison_image(img1_resized, img2_resized, diff_image)
            
            return {
                "similarity": float(correlation),
                "mean_difference": float(mean_diff),
                "spill_regions": spill_analysis,
                "image_shape": img1_resized.shape,
                "comparison_image": comparison_img,
                "has_changes": bool(mean_diff > 30),  # Threshold for significant changes (native bool for JSON)
                "spill_detected": bool(spill_analysis["region_count"] > 0 and spill_analysis["total_area"] > 1000)
            }
            
        except Exception as e:
            logger.error(f"Error comparing images: {e}")
            raise
    
    def create_comparison_image(self, img1: np.ndarray, img2: np.ndarray, diff: np.ndarray) -> np.ndarray:
        """Create side-by-side comparison visualization"""
        # Convert to color for visualization
        img1_color = cv2.cvtColor(img1, cv2.COLOR_GRAY2BGR)
        img2_color = cv2.cvtColor(img2, cv2.COLOR_GRAY2BGR)
        diff_color = cv2.applyColorMap(diff, cv2.COLORMAP_HOT)
        
        # Add labels
        cv2.putText(img1_color, "Image 1", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(img2_color, "Image 2", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(diff_color, "Difference", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        # Concatenate horizontally
        comparison = np.hstack([img1_color, img2_color, diff_color])
        
        return comparison
    
    def save_comparison_image(self, comparison_img: np.ndarray, output_path: str):
        """Save comparison image to file"""
        cv2.imwrite(output_path, comparison_img)
        logger.info(f"Saved comparison image to {output_path}")
