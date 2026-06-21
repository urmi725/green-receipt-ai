"""
Product Classifier - Categorize products using AI/ML
"""
import json
import re
from typing import Dict, List, Optional
from pathlib import Path
import os

class ProductClassifier:
    """Classify products into sustainability categories"""
    
    def __init__(self):
        """Initialize classifier with product categories database"""
        self.categories = self._load_categories()
        self.keywords = self._build_keyword_index()
    
    def _load_categories(self) -> Dict:
        """Load product categories from JSON file"""
        try:
            # Get path to product categories file
            base_dir = Path(__file__).resolve().parent.parent.parent
            categories_path = base_dir / 'data' / 'product_categories.json'
            
            if categories_path.exists():
                with open(categories_path, 'r') as f:
                    return json.load(f)
            else:
                # Return default categories if file doesn't exist
                return self._get_default_categories()
        except Exception as e:
            print(f"Error loading categories: {e}")
            return self._get_default_categories()
    
    def _get_default_categories(self) -> Dict:
        """Get default product categories"""
        return {
            "Fruits & Vegetables": {
                "keywords": ["apple", "banana", "orange", "tomato", "lettuce", "carrot", 
                           "potato", "onion", "garlic", "pepper", "cucumber", "spinach",
                           "broccoli", "cauliflower", "cabbage", "fruit", "vegetable"],
                "sustainability_base": 85,
                "carbon_footprint": "low"
            },
            "Meat & Seafood": {
                "keywords": ["beef", "chicken", "pork", "fish", "salmon", "tuna", 
                           "shrimp", "meat", "steak", "bacon", "sausage", "turkey"],
                "sustainability_base": 45,
                "carbon_footprint": "high"
            },
            "Dairy & Eggs": {
                "keywords": ["milk", "cheese", "yogurt", "butter", "cream", "egg",
                           "dairy", "cheddar", "mozzarella", "parmesan"],
                "sustainability_base": 60,
                "carbon_footprint": "medium"
            },
            "Bakery": {
                "keywords": ["bread", "bagel", "muffin", "croissant", "baguette",
                           "roll", "bun", "pastry", "cake", "cookie"],
                "sustainability_base": 70,
                "carbon_footprint": "low"
            },
            "Beverages": {
                "keywords": ["water", "juice", "soda", "coffee", "tea", "beer",
                           "wine", "cola", "drink", "beverage", "lemonade"],
                "sustainability_base": 65,
                "carbon_footprint": "medium"
            },
            "Snacks": {
                "keywords": ["chips", "crackers", "nuts", "popcorn", "pretzels",
                           "candy", "chocolate", "snack", "bar"],
                "sustainability_base": 55,
                "carbon_footprint": "medium"
            },
            "Frozen Foods": {
                "keywords": ["frozen", "ice cream", "pizza", "dinner", "meal"],
                "sustainability_base": 50,
                "carbon_footprint": "high"
            },
            "Canned Goods": {
                "keywords": ["canned", "can", "soup", "beans", "corn", "peas",
                           "tomatoes", "tuna", "sardines"],
                "sustainability_base": 60,
                "carbon_footprint": "medium"
            },
            "Condiments & Sauces": {
                "keywords": ["ketchup", "mustard", "mayo", "sauce", "dressing",
                           "oil", "vinegar", "salsa", "relish"],
                "sustainability_base": 65,
                "carbon_footprint": "low"
            },
            "Grains & Pasta": {
                "keywords": ["rice", "pasta", "noodles", "cereal", "oats",
                           "quinoa", "flour", "grain"],
                "sustainability_base": 75,
                "carbon_footprint": "low"
            },
            "Personal Care": {
                "keywords": ["shampoo", "soap", "toothpaste", "deodorant",
                           "lotion", "tissue", "toilet paper"],
                "sustainability_base": 50,
                "carbon_footprint": "medium"
            },
            "Household Cleaning": {
                "keywords": ["detergent", "cleaner", "bleach", "soap", "wipes",
                           "spray", "dish", "laundry"],
                "sustainability_base": 45,
                "carbon_footprint": "medium"
            },
            "Paper Products": {
                "keywords": ["paper", "towel", "napkin", "tissue", "plate",
                           "cup", "bag"],
                "sustainability_base": 40,
                "carbon_footprint": "high"
            }
        }
    
    def _build_keyword_index(self) -> Dict[str, str]:
        """Build keyword to category mapping"""
        keyword_index = {}
        for category, data in self.categories.items():
            for keyword in data.get('keywords', []):
                keyword_index[keyword.lower()] = category
        return keyword_index
    
    def classify_product(self, product_name: str) -> str:
        """
        Classify a product into a category
        Args:
            product_name: Name of the product
        Returns:
            Category name
        """
        product_lower = product_name.lower()
        
        # Try exact keyword match first
        for keyword, category in self.keywords.items():
            if keyword in product_lower:
                return category
        
        # Try fuzzy matching
        best_match = self._fuzzy_match(product_lower)
        if best_match:
            return best_match
        
        # Default category
        return "Other"
    
    def _fuzzy_match(self, product_name: str) -> Optional[str]:
        """
        Perform fuzzy matching for product classification
        Args:
            product_name: Product name in lowercase
        Returns:
            Best matching category or None
        """
        max_score = 0
        best_category = None
        
        for category, data in self.categories.items():
            score = 0
            keywords = data.get('keywords', [])
            
            for keyword in keywords:
                # Check for partial matches
                if keyword in product_name or product_name in keyword:
                    score += 1
                # Check for word boundaries
                if re.search(r'\b' + re.escape(keyword) + r'\b', product_name):
                    score += 2
            
            if score > max_score:
                max_score = score
                best_category = category
        
        return best_category if max_score > 0 else None
    
    def get_category_info(self, category: str) -> Dict:
        """
        Get detailed information about a category
        Args:
            category: Category name
        Returns:
            Category information dictionary
        """
        return self.categories.get(category, {
            "sustainability_base": 50,
            "carbon_footprint": "medium"
        })
    
    def classify_batch(self, products: List[str]) -> List[Dict]:
        """
        Classify multiple products at once
        Args:
            products: List of product names
        Returns:
            List of dictionaries with product and category
        """
        results = []
        for product in products:
            category = self.classify_product(product)
            category_info = self.get_category_info(category)
            results.append({
                'product': product,
                'category': category,
                'sustainability_base': category_info.get('sustainability_base', 50),
                'carbon_footprint': category_info.get('carbon_footprint', 'medium')
            })
        return results
    
    def get_all_categories(self) -> List[str]:
        """Get list of all available categories"""
        return list(self.categories.keys())
    
    def add_custom_category(self, category_name: str, keywords: List[str], 
                          sustainability_base: int = 50, 
                          carbon_footprint: str = "medium"):
        """
        Add a custom category
        Args:
            category_name: Name of the new category
            keywords: List of keywords for classification
            sustainability_base: Base sustainability score (0-100)
            carbon_footprint: Carbon footprint level (low/medium/high)
        """
        self.categories[category_name] = {
            "keywords": keywords,
            "sustainability_base": sustainability_base,
            "carbon_footprint": carbon_footprint
        }
        
        # Update keyword index
        for keyword in keywords:
            self.keywords[keyword.lower()] = category_name

# Made with Bob
