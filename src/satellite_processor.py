"""
Satellite Image Processor Module
Handles SAR image loading, preprocessing, and patch extraction
"""
import numpy as np
import cv2
from pathlib import Path
from typing import Tuple, List, Optional
import logging
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from config.config import SATELLITE_CONFIG, SATELLITE_DATA_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SatelliteProcessor:
    """Processes SAR satellite images for oil spill detection"""
    
    def __init__(self):
        self.config = SATELLITE_CONFIG
        self.patch_size = self.config["patch_size"]
        self.overlap = self.config["overlap"]
        
    def load_image(self, image_path: str) -> np.ndarray:
        """
        Load satellite image from file
        
        Args:
            image_path: Path to image file
            
        Returns:
            Image array
        """
        try:
            # Try loading with OpenCV (supports various formats)
            image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            
            if image is None:
                # Try with PIL/Pillow as fallback
                from PIL import Image
                image = np.array(Image.open(image_path).convert("L"))
            
            logger.info(f"Loaded image: {image.shape} from {image_path}")
            return image
        except Exception as e:
            logger.error(f"Error loading image {image_path}: {e}")
            raise
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess SAR image for analysis
        
        Args:
            image: Raw image array
            
        Returns:
            Preprocessed image
        """
        # Ensure grayscale
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Normalize to 0-255 range
        if image.max() > 255:
            image = (image / image.max() * 255).astype(np.uint8)
        elif image.dtype != np.uint8:
            image = image.astype(np.uint8)
        
        # Apply denoising (useful for SAR images)
        image = cv2.fastNlMeansDenoising(image, None, 10, 7, 21)
        
        # Enhance contrast using CLAHE (Contrast Limited Adaptive Histogram Equalization)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        image = clahe.apply(image)
        
        return image
    
    def extract_patches(self, image: np.ndarray) -> List[Tuple[np.ndarray, Tuple[int, int]]]:
        """
        Extract patches from image with overlap
        
        Args:
            image: Preprocessed image
            
        Returns:
            List of (patch, (row, col)) tuples
        """
        patches = []
        step = int(self.patch_size * (1 - self.overlap))
        
        rows, cols = image.shape
        row = 0
        
        while row + self.patch_size <= rows:
            col = 0
            while col + self.patch_size <= cols:
                patch = image[row:row + self.patch_size, col:col + self.patch_size]
                patches.append((patch, (row, col)))
                col += step
            row += step
        
        logger.info(f"Extracted {len(patches)} patches from image")
        return patches
    
    def create_patches_from_coordinates(self, image: np.ndarray, 
                                       coordinates: List[Tuple[float, float]],
                                       patch_size: int = None) -> List[np.ndarray]:
        """
        Extract patches centered at specific coordinates
        
        Args:
            image: Preprocessed image
            coordinates: List of (lat, lon) or (row, col) coordinates
            patch_size: Size of patch (default from config)
            
        Returns:
            List of patches
        """
        patch_size = patch_size or self.patch_size
        half_size = patch_size // 2
        patches = []
        
        rows, cols = image.shape
        
        for coord in coordinates:
            # If coordinates are in (lat, lon), convert to pixel coordinates
            # For now, assume coordinates are already in pixel space (row, col)
            if len(coord) == 2:
                row, col = int(coord[0]), int(coord[1])
                
                # Ensure patch is within image bounds
                row_start = max(0, row - half_size)
                row_end = min(rows, row + half_size)
                col_start = max(0, col - half_size)
                col_end = min(cols, col + half_size)
                
                patch = image[row_start:row_end, col_start:col_end]
                
                # Resize if patch is smaller than expected (edge cases)
                if patch.shape[0] != patch_size or patch.shape[1] != patch_size:
                    patch = cv2.resize(patch, (patch_size, patch_size))
                
                patches.append(patch)
        
        logger.info(f"Extracted {len(patches)} patches from coordinates")
        return patches
    
    def process_image(self, image_path: str, 
                     coordinates: Optional[List[Tuple[float, float]]] = None) -> List[np.ndarray]:
        """
        Complete image processing pipeline
        
        Args:
            image_path: Path to satellite image
            coordinates: Optional list of coordinates to extract patches from
            
        Returns:
            List of preprocessed patches
        """
        # Load image
        image = self.load_image(image_path)
        
        # Preprocess
        image = self.preprocess_image(image)
        
        # Extract patches
        if coordinates:
            patches = self.create_patches_from_coordinates(image, coordinates)
        else:
            patch_data = self.extract_patches(image)
            patches = [patch for patch, _ in patch_data]
        
        return patches
    
    def save_processed_image(self, image: np.ndarray, output_path: str):
        """
        Save processed image to disk
        
        Args:
            image: Processed image array
            output_path: Output file path
        """
        cv2.imwrite(output_path, image)
        logger.info(f"Saved processed image to {output_path}")
