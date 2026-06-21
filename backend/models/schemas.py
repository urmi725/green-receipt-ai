"""
Data schemas and validation for Green Receipt AI
"""
from dataclasses import dataclass
from typing import List, Optional, Dict
from datetime import datetime

@dataclass
class ProductSchema:
    """Schema for product data"""
    name: str
    category: Optional[str] = None
    price: float = 0.0
    quantity: int = 1
    carbon_footprint: float = 0.0
    packaging_score: float = 0.0
    local_sourcing: bool = False
    organic: bool = False
    recyclable: bool = False

@dataclass
class ReceiptSchema:
    """Schema for receipt data"""
    filename: str
    upload_date: datetime
    total_items: int = 0
    total_amount: float = 0.0
    sustainability_score: float = 0.0
    store_name: Optional[str] = None
    products: List[ProductSchema] = None

@dataclass
class SustainabilityScoreSchema:
    """Schema for sustainability scoring"""
    overall_score: float
    carbon_score: float
    packaging_score: float
    sourcing_score: float
    breakdown: Dict[str, float]
    grade: str  # A, B, C, D, F
    
    def __post_init__(self):
        """Calculate grade based on overall score"""
        if self.overall_score >= 90:
            self.grade = 'A'
        elif self.overall_score >= 80:
            self.grade = 'B'
        elif self.overall_score >= 70:
            self.grade = 'C'
        elif self.overall_score >= 60:
            self.grade = 'D'
        else:
            self.grade = 'F'

@dataclass
class RecommendationSchema:
    """Schema for green product recommendations"""
    original_product: str
    alternative_product: str
    category: str
    sustainability_improvement: float
    price_difference: float
    carbon_savings: float
    reason: str
    availability: str

@dataclass
class OCRResultSchema:
    """Schema for OCR results"""
    text: str
    confidence: float
    language: str = 'en'
    processing_time: float = 0.0

@dataclass
class AnalysisResultSchema:
    """Schema for complete analysis results"""
    receipt_id: int
    products: List[ProductSchema]
    sustainability_score: SustainabilityScoreSchema
    recommendations: List[RecommendationSchema]
    green_swap_score: float
    potential_savings: float
    environmental_impact: Dict[str, any]

# Validation functions
def validate_product_name(name: str) -> bool:
    """Validate product name"""
    return len(name) > 0 and len(name) <= 200

def validate_price(price: float) -> bool:
    """Validate price"""
    return price >= 0

def validate_score(score: float) -> bool:
    """Validate score (0-100)"""
    return 0 <= score <= 100

def validate_category(category: str, valid_categories: List[str]) -> bool:
    """Validate product category"""
    return category in valid_categories

# Category definitions
PRODUCT_CATEGORIES = [
    'Fruits & Vegetables',
    'Meat & Seafood',
    'Dairy & Eggs',
    'Bakery',
    'Beverages',
    'Snacks',
    'Frozen Foods',
    'Canned Goods',
    'Condiments & Sauces',
    'Grains & Pasta',
    'Personal Care',
    'Household Cleaning',
    'Paper Products',
    'Other'
]

# Sustainability criteria
SUSTAINABILITY_CRITERIA = {
    'carbon_footprint': {
        'weight': 0.3,
        'description': 'Carbon emissions from production and transport'
    },
    'packaging': {
        'weight': 0.25,
        'description': 'Environmental impact of packaging materials'
    },
    'local_sourcing': {
        'weight': 0.2,
        'description': 'Products sourced locally to reduce transport emissions'
    },
    'organic': {
        'weight': 0.15,
        'description': 'Organic certification and sustainable farming practices'
    },
    'recyclability': {
        'weight': 0.1,
        'description': 'Recyclability of packaging materials'
    }
}

# Response templates
def success_response(data: dict, message: str = 'Success') -> dict:
    """Create success response"""
    return {
        'status': 'success',
        'message': message,
        'data': data
    }

def error_response(message: str, code: int = 400) -> tuple:
    """Create error response"""
    return {
        'status': 'error',
        'message': message
    }, code

# Made with Bob
