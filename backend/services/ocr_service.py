"""
OCR Service - Extract text from receipt images
Supports multiple OCR engines: Tesseract, Google Vision, EasyOCR
"""
import pytesseract
from PIL import Image
import cv2
import numpy as np
import re
from typing import Dict, List, Tuple
import os

class OCRService:
    """Service for extracting text from receipt images"""
    
    def __init__(self, engine='tesseract'):
        """
        Initialize OCR service
        Args:
            engine: OCR engine to use ('tesseract', 'google_vision', 'easyocr')
        """
        self.engine = engine
        
        # Set Tesseract path for Windows
        if os.name == 'nt':
            pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    
    def preprocess_image(self, image_path: str) -> np.ndarray:
        """
        Preprocess image for better OCR accuracy
        Args:
            image_path: Path to the image file
        Returns:
            Preprocessed image as numpy array
        """
        # Read image
        img = cv2.imread(image_path)
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply thresholding to get binary image
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Denoise
        denoised = cv2.fastNlMeansDenoising(thresh, None, 10, 7, 21)
        
        # Deskew if needed
        # (Add deskewing logic here if needed)
        
        return denoised
    
    def extract_text(self, image_path: str) -> Dict:
        """
        Extract text from receipt image
        Args:
            image_path: Path to the receipt image
        Returns:
            Dictionary with extracted text and confidence
        """
        try:
            # Preprocess image
            processed_img = self.preprocess_image(image_path)
            
            if self.engine == 'tesseract':
                return self._extract_with_tesseract(processed_img)
            elif self.engine == 'google_vision':
                return self._extract_with_google_vision(image_path)
            elif self.engine == 'easyocr':
                return self._extract_with_easyocr(image_path)
            else:
                raise ValueError(f"Unsupported OCR engine: {self.engine}")
        
        except Exception as e:
            return {
                'text': '',
                'confidence': 0.0,
                'error': str(e)
            }
    
    def _extract_with_tesseract(self, image: np.ndarray) -> Dict:
        """Extract text using Tesseract OCR"""
        # Get text with confidence
        data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
        
        # Extract text
        text = pytesseract.image_to_string(image)
        
        # Calculate average confidence
        confidences = [int(conf) for conf in data['conf'] if int(conf) > 0]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0
        
        return {
            'text': text,
            'confidence': avg_confidence,
            'engine': 'tesseract'
        }
    
    def _extract_with_google_vision(self, image_path: str) -> Dict:
        """Extract text using Google Cloud Vision API"""
        # TODO: Implement Google Vision API
        # Requires google-cloud-vision library and API key
        return {
            'text': '',
            'confidence': 0.0,
            'engine': 'google_vision',
            'error': 'Google Vision API not implemented yet'
        }
    
    def _extract_with_easyocr(self, image_path: str) -> Dict:
        """Extract text using EasyOCR"""
        try:
            import easyocr
            reader = easyocr.Reader(['en'])
            results = reader.readtext(image_path)
            
            # Combine all text
            text = '\n'.join([result[1] for result in results])
            
            # Calculate average confidence
            confidences = [result[2] for result in results]
            avg_confidence = sum(confidences) / len(confidences) * 100 if confidences else 0
            
            return {
                'text': text,
                'confidence': avg_confidence,
                'engine': 'easyocr'
            }
        except Exception as e:
            return {
                'text': '',
                'confidence': 0.0,
                'engine': 'easyocr',
                'error': str(e)
            }
    
    def parse_receipt(self, text: str) -> List[Dict]:
        """
        Parse receipt text to extract products and prices
        Args:
            text: Raw OCR text from receipt
        Returns:
            List of products with names and prices
        """
        products = []
        lines = text.split('\n')
        
        # Patterns for matching products and prices
        price_pattern = r'\$?\d+\.\d{2}|\d+,\d{2}'
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Look for price in the line
            price_match = re.search(price_pattern, line)
            
            if price_match:
                price_str = price_match.group()
                price = float(price_str.replace('$', '').replace(',', '.'))
                
                # Extract product name (text before price)
                product_name = line[:price_match.start()].strip()
                
                # Clean product name
                product_name = re.sub(r'^\d+\s*x?\s*', '', product_name)  # Remove quantity prefix
                product_name = product_name.strip()
                
                if product_name and len(product_name) > 2:
                    products.append({
                        'name': product_name,
                        'price': price,
                        'quantity': 1
                    })
        
        return products
    
    def extract_store_info(self, text: str) -> Dict:
        """
        Extract store information from receipt
        Args:
            text: Raw OCR text
        Returns:
            Dictionary with store name, address, date, etc.
        """
        lines = text.split('\n')
        
        store_info = {
            'store_name': '',
            'address': '',
            'date': '',
            'total': 0.0
        }
        
        # Try to extract store name (usually first few lines)
        if lines:
            store_info['store_name'] = lines[0].strip()
        
        # Look for date patterns
        date_pattern = r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}'
        for line in lines:
            date_match = re.search(date_pattern, line)
            if date_match:
                store_info['date'] = date_match.group()
                break
        
        # Look for total
        total_pattern = r'(?:total|sum|amount)[\s:]*\$?\d+\.\d{2}'
        for line in lines:
            total_match = re.search(total_pattern, line.lower())
            if total_match:
                price_match = re.search(r'\d+\.\d{2}', total_match.group())
                if price_match:
                    store_info['total'] = float(price_match.group())
                    break
        
        return store_info
    
    def validate_receipt(self, text: str) -> bool:
        """
        Validate if the extracted text looks like a receipt
        Args:
            text: Extracted text
        Returns:
            True if text appears to be from a receipt
        """
        # Check for common receipt indicators
        indicators = [
            r'\$\d+\.\d{2}',  # Price format
            r'total',
            r'subtotal',
            r'tax',
            r'receipt',
            r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}'  # Date
        ]
        
        text_lower = text.lower()
        matches = sum(1 for pattern in indicators if re.search(pattern, text_lower))
        
        # Consider valid if at least 2 indicators are present
        return matches >= 2

# Made with Bob
