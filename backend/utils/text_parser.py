"""
Text Parser - Extract structured data from OCR text
"""
import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime

class TextParser:
    """Parse receipt text to extract structured information"""
    
    def __init__(self):
        """Initialize text parser with patterns"""
        self.price_patterns = [
            r'\$\s*\d+\.\d{2}',  # $10.99
            r'\d+\.\d{2}\s*\$',  # 10.99$
            r'\d+,\d{2}',        # 10,99 (European format)
        ]
        
        self.date_patterns = [
            r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}',  # 12/31/2023 or 31-12-23
            r'\d{4}[/-]\d{1,2}[/-]\d{1,2}',    # 2023-12-31
            r'\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{2,4}',  # 31 Dec 2023
        ]
        
        self.total_keywords = [
            'total', 'sum', 'amount', 'grand total', 'balance', 'due'
        ]
        
        self.tax_keywords = [
            'tax', 'vat', 'gst', 'sales tax'
        ]
    
    def parse_products(self, text: str) -> List[Dict]:
        """
        Extract products with prices from receipt text
        Args:
            text: Raw OCR text
        Returns:
            List of product dictionaries
        """
        products = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or len(line) < 3:
                continue
            
            # Skip header/footer lines
            if self._is_header_or_footer(line):
                continue
            
            # Try to extract product and price
            product_data = self._extract_product_from_line(line)
            if product_data:
                products.append(product_data)
        
        return products
    
    def _extract_product_from_line(self, line: str) -> Optional[Dict]:
        """
        Extract product name and price from a single line
        Args:
            line: Single line of text
        Returns:
            Product dictionary or None
        """
        # Find price in line
        price_match = None
        price_value = 0.0
        
        for pattern in self.price_patterns:
            match = re.search(pattern, line)
            if match:
                price_match = match
                price_str = match.group()
                # Clean and convert to float
                price_str = price_str.replace('$', '').replace(',', '.').strip()
                try:
                    price_value = float(price_str)
                except ValueError:
                    continue
                break
        
        if not price_match:
            return None
        
        # Extract product name (text before price)
        product_name = line[:price_match.start()].strip()
        
        # Clean product name
        product_name = self._clean_product_name(product_name)
        
        if not product_name or len(product_name) < 2:
            return None
        
        # Extract quantity if present
        quantity = self._extract_quantity(product_name)
        if quantity > 1:
            # Remove quantity from name
            product_name = re.sub(r'^\d+\s*x?\s*', '', product_name, flags=re.IGNORECASE).strip()
        
        return {
            'name': product_name,
            'price': price_value,
            'quantity': quantity,
            'line': line
        }
    
    def _clean_product_name(self, name: str) -> str:
        """
        Clean product name by removing unwanted characters
        Args:
            name: Raw product name
        Returns:
            Cleaned product name
        """
        # Remove leading numbers and special characters
        name = re.sub(r'^[\d\s\-\*\.]+', '', name)
        
        # Remove trailing special characters
        name = re.sub(r'[\-\*\.]+$', '', name)
        
        # Remove multiple spaces
        name = re.sub(r'\s+', ' ', name)
        
        return name.strip()
    
    def _extract_quantity(self, text: str) -> int:
        """
        Extract quantity from text
        Args:
            text: Text that may contain quantity
        Returns:
            Quantity (default 1)
        """
        # Look for patterns like "2x", "2 x", "2 X"
        match = re.search(r'^(\d+)\s*x\s*', text, re.IGNORECASE)
        if match:
            return int(match.group(1))
        
        return 1
    
    def _is_header_or_footer(self, line: str) -> bool:
        """
        Check if line is likely a header or footer
        Args:
            line: Line of text
        Returns:
            True if header/footer
        """
        line_lower = line.lower()
        
        # Common header/footer keywords
        skip_keywords = [
            'receipt', 'invoice', 'store', 'address', 'phone', 'tel',
            'thank you', 'thanks', 'visit', 'cashier', 'register',
            'date', 'time', 'transaction', 'card', 'change', 'cash',
            'subtotal', 'total', 'tax', 'discount'
        ]
        
        return any(keyword in line_lower for keyword in skip_keywords)
    
    def extract_store_name(self, text: str) -> Optional[str]:
        """
        Extract store name from receipt
        Args:
            text: Receipt text
        Returns:
            Store name or None
        """
        lines = text.split('\n')
        
        # Store name is usually in first few lines
        for line in lines[:5]:
            line = line.strip()
            if len(line) > 3 and not re.search(r'\d', line):
                # Line without numbers is likely store name
                return line
        
        return None
    
    def extract_date(self, text: str) -> Optional[str]:
        """
        Extract date from receipt
        Args:
            text: Receipt text
        Returns:
            Date string or None
        """
        for pattern in self.date_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group()
        
        return None
    
    def extract_total(self, text: str) -> Optional[float]:
        """
        Extract total amount from receipt
        Args:
            text: Receipt text
        Returns:
            Total amount or None
        """
        lines = text.split('\n')
        
        # Look for total in last few lines
        for line in reversed(lines[-10:]):
            line_lower = line.lower()
            
            # Check if line contains total keyword
            if any(keyword in line_lower for keyword in self.total_keywords):
                # Extract price from this line
                for pattern in self.price_patterns:
                    match = re.search(pattern, line)
                    if match:
                        price_str = match.group()
                        price_str = price_str.replace('$', '').replace(',', '.').strip()
                        try:
                            return float(price_str)
                        except ValueError:
                            continue
        
        return None
    
    def extract_tax(self, text: str) -> Optional[float]:
        """
        Extract tax amount from receipt
        Args:
            text: Receipt text
        Returns:
            Tax amount or None
        """
        lines = text.split('\n')
        
        for line in lines:
            line_lower = line.lower()
            
            # Check if line contains tax keyword
            if any(keyword in line_lower for keyword in self.tax_keywords):
                # Extract price from this line
                for pattern in self.price_patterns:
                    match = re.search(pattern, line)
                    if match:
                        price_str = match.group()
                        price_str = price_str.replace('$', '').replace(',', '.').strip()
                        try:
                            return float(price_str)
                        except ValueError:
                            continue
        
        return None
    
    def parse_receipt_full(self, text: str) -> Dict:
        """
        Parse complete receipt information
        Args:
            text: Receipt text
        Returns:
            Dictionary with all extracted information
        """
        return {
            'store_name': self.extract_store_name(text),
            'date': self.extract_date(text),
            'products': self.parse_products(text),
            'total': self.extract_total(text),
            'tax': self.extract_tax(text),
            'raw_text': text
        }
    
    def validate_receipt_data(self, receipt_data: Dict) -> Tuple[bool, List[str]]:
        """
        Validate parsed receipt data
        Args:
            receipt_data: Parsed receipt dictionary
        Returns:
            Tuple of (is_valid, list of errors)
        """
        errors = []
        
        # Check if products were found
        if not receipt_data.get('products'):
            errors.append("No products found in receipt")
        
        # Check if total is reasonable
        total = receipt_data.get('total', 0)
        if total <= 0:
            errors.append("Invalid or missing total amount")
        
        # Check if product prices sum to approximately total
        if receipt_data.get('products'):
            products_sum = sum(p['price'] * p.get('quantity', 1) 
                             for p in receipt_data['products'])
            
            if total > 0 and abs(products_sum - total) > total * 0.2:
                errors.append("Product prices don't match total (may include tax/discounts)")
        
        return len(errors) == 0, errors
    
    def format_receipt_summary(self, receipt_data: Dict) -> str:
        """
        Format receipt data as human-readable summary
        Args:
            receipt_data: Parsed receipt dictionary
        Returns:
            Formatted summary string
        """
        lines = []
        
        if receipt_data.get('store_name'):
            lines.append(f"Store: {receipt_data['store_name']}")
        
        if receipt_data.get('date'):
            lines.append(f"Date: {receipt_data['date']}")
        
        lines.append(f"\nProducts ({len(receipt_data.get('products', []))}):")
        
        for product in receipt_data.get('products', []):
            qty = product.get('quantity', 1)
            price = product['price']
            name = product['name']
            lines.append(f"  {qty}x {name}: ${price:.2f}")
        
        if receipt_data.get('tax'):
            lines.append(f"\nTax: ${receipt_data['tax']:.2f}")
        
        if receipt_data.get('total'):
            lines.append(f"Total: ${receipt_data['total']:.2f}")
        
        return '\n'.join(lines)

# Made with Bob
