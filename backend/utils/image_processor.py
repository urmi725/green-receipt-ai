"""
Image Processor - Utilities for image preprocessing
"""
import cv2
import numpy as np
from PIL import Image
from typing import Tuple, Optional
import os

class ImageProcessor:
    """Process and enhance images for better OCR results"""
    
    def __init__(self):
        """Initialize image processor"""
        self.supported_formats = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff']
    
    def load_image(self, image_path: str) -> Optional[np.ndarray]:
        """
        Load image from file
        Args:
            image_path: Path to image file
        Returns:
            Image as numpy array or None if error
        """
        try:
            if not os.path.exists(image_path):
                raise FileNotFoundError(f"Image not found: {image_path}")
            
            # Load with OpenCV
            img = cv2.imread(image_path)
            
            if img is None:
                # Try with PIL for other formats
                pil_img = Image.open(image_path)
                img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
            
            return img
        
        except Exception as e:
            print(f"Error loading image: {e}")
            return None
    
    def resize_image(self, image: np.ndarray, max_width: int = 1920, 
                    max_height: int = 1080) -> np.ndarray:
        """
        Resize image while maintaining aspect ratio
        Args:
            image: Input image
            max_width: Maximum width
            max_height: Maximum height
        Returns:
            Resized image
        """
        height, width = image.shape[:2]
        
        # Calculate scaling factor
        scale = min(max_width / width, max_height / height, 1.0)
        
        if scale < 1.0:
            new_width = int(width * scale)
            new_height = int(height * scale)
            return cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_AREA)
        
        return image
    
    def convert_to_grayscale(self, image: np.ndarray) -> np.ndarray:
        """
        Convert image to grayscale
        Args:
            image: Input image
        Returns:
            Grayscale image
        """
        if len(image.shape) == 3:
            return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return image
    
    def apply_threshold(self, image: np.ndarray, method: str = 'otsu') -> np.ndarray:
        """
        Apply thresholding to image
        Args:
            image: Grayscale image
            method: Thresholding method ('otsu', 'adaptive', 'binary')
        Returns:
            Thresholded image
        """
        if method == 'otsu':
            _, thresh = cv2.threshold(image, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        elif method == 'adaptive':
            thresh = cv2.adaptiveThreshold(
                image, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                cv2.THRESH_BINARY, 11, 2
            )
        else:  # binary
            _, thresh = cv2.threshold(image, 127, 255, cv2.THRESH_BINARY)
        
        return thresh
    
    def denoise(self, image: np.ndarray) -> np.ndarray:
        """
        Remove noise from image
        Args:
            image: Input image
        Returns:
            Denoised image
        """
        return cv2.fastNlMeansDenoising(image, None, 10, 7, 21)
    
    def deskew(self, image: np.ndarray) -> np.ndarray:
        """
        Correct skew in image
        Args:
            image: Input image
        Returns:
            Deskewed image
        """
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # Detect edges
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        
        # Detect lines using Hough transform
        lines = cv2.HoughLines(edges, 1, np.pi / 180, 200)
        
        if lines is not None:
            # Calculate average angle
            angles = []
            for rho, theta in lines[:, 0]:
                angle = np.degrees(theta) - 90
                angles.append(angle)
            
            median_angle = np.median(angles)
            
            # Rotate image if skew is significant
            if abs(median_angle) > 0.5:
                return self.rotate_image(image, median_angle)
        
        return image
    
    def rotate_image(self, image: np.ndarray, angle: float) -> np.ndarray:
        """
        Rotate image by specified angle
        Args:
            image: Input image
            angle: Rotation angle in degrees
        Returns:
            Rotated image
        """
        height, width = image.shape[:2]
        center = (width // 2, height // 2)
        
        # Get rotation matrix
        matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        
        # Perform rotation
        rotated = cv2.warpAffine(image, matrix, (width, height), 
                                flags=cv2.INTER_CUBIC, 
                                borderMode=cv2.BORDER_REPLICATE)
        
        return rotated
    
    def enhance_contrast(self, image: np.ndarray) -> np.ndarray:
        """
        Enhance image contrast
        Args:
            image: Input image
        Returns:
            Enhanced image
        """
        # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        
        if len(image.shape) == 3:
            # Convert to LAB color space
            lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            
            # Apply CLAHE to L channel
            l = clahe.apply(l)
            
            # Merge channels
            enhanced = cv2.merge([l, a, b])
            enhanced = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
        else:
            enhanced = clahe.apply(image)
        
        return enhanced
    
    def remove_shadows(self, image: np.ndarray) -> np.ndarray:
        """
        Remove shadows from image
        Args:
            image: Input image
        Returns:
            Image with reduced shadows
        """
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # Dilate to remove text
        dilated = cv2.dilate(gray, np.ones((7, 7), np.uint8))
        
        # Blur to get background
        bg = cv2.medianBlur(dilated, 21)
        
        # Calculate difference
        diff = 255 - cv2.absdiff(gray, bg)
        
        # Normalize
        normalized = cv2.normalize(diff, None, alpha=0, beta=255, 
                                  norm_type=cv2.NORM_MINMAX, dtype=cv2.CV_8UC1)
        
        return normalized
    
    def preprocess_for_ocr(self, image_path: str) -> Optional[np.ndarray]:
        """
        Complete preprocessing pipeline for OCR
        Args:
            image_path: Path to image file
        Returns:
            Preprocessed image ready for OCR
        """
        # Load image
        img = self.load_image(image_path)
        if img is None:
            return None
        
        # Resize if too large
        img = self.resize_image(img)
        
        # Convert to grayscale
        gray = self.convert_to_grayscale(img)
        
        # Remove shadows
        no_shadow = self.remove_shadows(gray)
        
        # Enhance contrast
        enhanced = self.enhance_contrast(no_shadow)
        
        # Denoise
        denoised = self.denoise(enhanced)
        
        # Apply threshold
        thresh = self.apply_threshold(denoised, method='otsu')
        
        # Deskew
        deskewed = self.deskew(thresh)
        
        return deskewed
    
    def save_image(self, image: np.ndarray, output_path: str) -> bool:
        """
        Save processed image
        Args:
            image: Image to save
            output_path: Output file path
        Returns:
            True if successful, False otherwise
        """
        try:
            cv2.imwrite(output_path, image)
            return True
        except Exception as e:
            print(f"Error saving image: {e}")
            return False
    
    def get_image_info(self, image_path: str) -> dict:
        """
        Get image information
        Args:
            image_path: Path to image file
        Returns:
            Dictionary with image info
        """
        img = self.load_image(image_path)
        if img is None:
            return {}
        
        height, width = img.shape[:2]
        channels = img.shape[2] if len(img.shape) == 3 else 1
        
        return {
            'width': width,
            'height': height,
            'channels': channels,
            'size_bytes': os.path.getsize(image_path),
            'format': os.path.splitext(image_path)[1]
        }

# Made with Bob
