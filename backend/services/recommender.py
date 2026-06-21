"""
Green Recommender - Suggest eco-friendly alternatives using LLM
"""
import json
import os
from typing import Dict, List, Optional
from pathlib import Path

class GreenRecommender:
    """Recommend green alternatives for products"""
    
    def __init__(self):
        """Initialize recommender with alternatives database"""
        self.alternatives = self._load_alternatives()
        self.use_llm = self._check_llm_availability()
    
    def _load_alternatives(self) -> Dict:
        """Load green alternatives from JSON file"""
        try:
            base_dir = Path(__file__).resolve().parent.parent.parent
            alternatives_path = base_dir / 'data' / 'green_alternatives.json'
            
            if alternatives_path.exists():
                with open(alternatives_path, 'r') as f:
                    return json.load(f)
            else:
                return self._get_default_alternatives()
        except Exception as e:
            print(f"Error loading alternatives: {e}")
            return self._get_default_alternatives()
    
    def _get_default_alternatives(self) -> Dict:
        """Get default green alternatives"""
        return {
            "Meat & Seafood": [
                {
                    "original": "Beef",
                    "alternative": "Plant-based meat (Beyond/Impossible)",
                    "sustainability_improvement": 85,
                    "carbon_savings": 5.5,
                    "price_difference": 0.20,
                    "reason": "Plant-based alternatives reduce carbon emissions by 90%",
                    "availability": "Most supermarkets"
                },
                {
                    "original": "Chicken",
                    "alternative": "Tofu or Tempeh",
                    "sustainability_improvement": 70,
                    "carbon_savings": 3.5,
                    "price_difference": -0.30,
                    "reason": "Soy-based proteins have much lower environmental impact",
                    "availability": "Widely available"
                }
            ],
            "Paper Products": [
                {
                    "original": "Paper towels",
                    "alternative": "Reusable cloth towels",
                    "sustainability_improvement": 95,
                    "carbon_savings": 2.8,
                    "price_difference": -2.00,
                    "reason": "Eliminates single-use waste and saves money long-term",
                    "availability": "Any store"
                },
                {
                    "original": "Disposable plates",
                    "alternative": "Bamboo or compostable plates",
                    "sustainability_improvement": 60,
                    "carbon_savings": 1.5,
                    "price_difference": 0.50,
                    "reason": "Biodegradable and renewable resource",
                    "availability": "Eco-friendly stores"
                }
            ],
            "Household Cleaning": [
                {
                    "original": "Chemical cleaners",
                    "alternative": "Eco-friendly cleaning products",
                    "sustainability_improvement": 75,
                    "carbon_savings": 1.8,
                    "price_difference": 0.30,
                    "reason": "Non-toxic, biodegradable ingredients",
                    "availability": "Most supermarkets"
                },
                {
                    "original": "Plastic bottles",
                    "alternative": "Concentrated refills",
                    "sustainability_improvement": 80,
                    "carbon_savings": 2.0,
                    "price_difference": -0.50,
                    "reason": "Reduces plastic waste by 90%",
                    "availability": "Specialty stores"
                }
            ],
            "Personal Care": [
                {
                    "original": "Plastic toothbrush",
                    "alternative": "Bamboo toothbrush",
                    "sustainability_improvement": 85,
                    "carbon_savings": 0.5,
                    "price_difference": 0.10,
                    "reason": "Biodegradable and sustainable material",
                    "availability": "Most stores"
                },
                {
                    "original": "Liquid soap in plastic",
                    "alternative": "Bar soap",
                    "sustainability_improvement": 70,
                    "carbon_savings": 0.8,
                    "price_difference": -0.20,
                    "reason": "Minimal packaging, lasts longer",
                    "availability": "Everywhere"
                }
            ],
            "Beverages": [
                {
                    "original": "Bottled water",
                    "alternative": "Reusable water bottle + filter",
                    "sustainability_improvement": 90,
                    "carbon_savings": 0.9,
                    "price_difference": -5.00,
                    "reason": "Eliminates plastic bottle waste",
                    "availability": "Any store"
                },
                {
                    "original": "Canned soda",
                    "alternative": "SodaStream or similar",
                    "sustainability_improvement": 75,
                    "carbon_savings": 1.2,
                    "price_difference": -1.00,
                    "reason": "Reduces packaging and transport emissions",
                    "availability": "Electronics stores"
                }
            ],
            "Snacks": [
                {
                    "original": "Individually wrapped snacks",
                    "alternative": "Bulk snacks in reusable containers",
                    "sustainability_improvement": 80,
                    "carbon_savings": 1.0,
                    "price_difference": -0.40,
                    "reason": "Reduces packaging waste significantly",
                    "availability": "Bulk stores"
                }
            ],
            "Dairy & Eggs": [
                {
                    "original": "Regular milk",
                    "alternative": "Oat or almond milk",
                    "sustainability_improvement": 65,
                    "carbon_savings": 1.8,
                    "price_difference": 0.30,
                    "reason": "Plant-based milk has lower carbon footprint",
                    "availability": "Most supermarkets"
                }
            ]
        }
    
    def _check_llm_availability(self) -> bool:
        """Check if LLM API is available"""
        api_key = os.environ.get('OPENAI_API_KEY', '')
        return len(api_key) > 0
    
    def get_recommendations(self, products: List[Dict]) -> List[Dict]:
        """
        Get green alternatives for products
        Args:
            products: List of product dictionaries with category
        Returns:
            List of recommendation dictionaries
        """
        recommendations = []
        
        for product in products:
            category = product.get('category', 'Other')
            product_name = product.get('name', '')
            
            # Get alternatives for this category
            category_alternatives = self.alternatives.get(category, [])
            
            # Find matching alternatives
            for alt in category_alternatives:
                # Simple keyword matching
                if self._matches_product(product_name, alt['original']):
                    recommendations.append({
                        'original_product': product_name,
                        'alternative_product': alt['alternative'],
                        'category': category,
                        'sustainability_improvement': alt['sustainability_improvement'],
                        'carbon_savings': alt['carbon_savings'],
                        'price_difference': alt['price_difference'],
                        'reason': alt['reason'],
                        'availability': alt['availability']
                    })
                    break
            
            # If no match found, try LLM recommendation
            if not any(r['original_product'] == product_name for r in recommendations):
                if self.use_llm:
                    llm_rec = self._get_llm_recommendation(product_name, category)
                    if llm_rec:
                        recommendations.append(llm_rec)
                else:
                    # Provide generic recommendation
                    generic_rec = self._get_generic_recommendation(product_name, category)
                    if generic_rec:
                        recommendations.append(generic_rec)
        
        return recommendations
    
    def _matches_product(self, product_name: str, original: str) -> bool:
        """Check if product matches the original product in alternatives"""
        product_lower = product_name.lower()
        original_lower = original.lower()
        
        # Check for keyword matches
        keywords = original_lower.split()
        return any(keyword in product_lower for keyword in keywords)
    
    def _get_llm_recommendation(self, product_name: str, category: str) -> Optional[Dict]:
        """
        Get recommendation using LLM (OpenAI)
        Args:
            product_name: Name of the product
            category: Product category
        Returns:
            Recommendation dictionary or None
        """
        try:
            import openai
            
            openai.api_key = os.environ.get('OPENAI_API_KEY')
            
            prompt = f"""Suggest a sustainable, eco-friendly alternative for this product:
Product: {product_name}
Category: {category}

Provide a JSON response with:
- alternative: name of eco-friendly alternative
- sustainability_improvement: score 0-100
- carbon_savings: estimated kg CO2 saved
- price_difference: price difference in dollars (negative if cheaper)
- reason: brief explanation (max 100 chars)
- availability: where to find it

Keep response concise and practical."""

            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a sustainability expert providing eco-friendly product recommendations."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=200
            )
            
            # Parse LLM response
            content = response.choices[0].message.content
            rec_data = json.loads(content)
            
            return {
                'original_product': product_name,
                'alternative_product': rec_data.get('alternative', 'Eco-friendly alternative'),
                'category': category,
                'sustainability_improvement': rec_data.get('sustainability_improvement', 50),
                'carbon_savings': rec_data.get('carbon_savings', 1.0),
                'price_difference': rec_data.get('price_difference', 0.0),
                'reason': rec_data.get('reason', 'More sustainable option'),
                'availability': rec_data.get('availability', 'Check local stores')
            }
        
        except Exception as e:
            print(f"LLM recommendation error: {e}")
            return None
    
    def _get_generic_recommendation(self, product_name: str, category: str) -> Optional[Dict]:
        """
        Get generic recommendation based on category
        Args:
            product_name: Name of the product
            category: Product category
        Returns:
            Generic recommendation dictionary
        """
        generic_recommendations = {
            'Meat & Seafood': {
                'alternative': 'Plant-based alternative',
                'improvement': 70,
                'savings': 3.0,
                'reason': 'Lower carbon footprint and environmental impact'
            },
            'Paper Products': {
                'alternative': 'Reusable or recycled alternative',
                'improvement': 85,
                'savings': 2.0,
                'reason': 'Reduces waste and saves resources'
            },
            'Household Cleaning': {
                'alternative': 'Eco-friendly cleaning product',
                'improvement': 65,
                'savings': 1.5,
                'reason': 'Non-toxic and biodegradable'
            },
            'Personal Care': {
                'alternative': 'Natural or organic alternative',
                'improvement': 60,
                'savings': 1.0,
                'reason': 'Better for environment and health'
            },
            'Beverages': {
                'alternative': 'Reusable container option',
                'improvement': 75,
                'savings': 0.8,
                'reason': 'Eliminates single-use packaging'
            },
            'Frozen Foods': {
                'alternative': 'Fresh or locally sourced option',
                'improvement': 55,
                'savings': 1.2,
                'reason': 'Reduces energy use and transport emissions'
            }
        }
        
        if category in generic_recommendations:
            rec = generic_recommendations[category]
            return {
                'original_product': product_name,
                'alternative_product': rec['alternative'],
                'category': category,
                'sustainability_improvement': rec['improvement'],
                'carbon_savings': rec['savings'],
                'price_difference': 0.0,
                'reason': rec['reason'],
                'availability': 'Check local eco-friendly stores'
            }
        
        return None
    
    def calculate_total_impact(self, recommendations: List[Dict]) -> Dict:
        """
        Calculate total environmental impact of recommendations
        Args:
            recommendations: List of recommendations
        Returns:
            Dictionary with total impact metrics
        """
        if not recommendations:
            return {
                'total_carbon_savings': 0,
                'total_cost_savings': 0,
                'avg_sustainability_improvement': 0,
                'recommendation_count': 0
            }
        
        total_carbon = sum(r.get('carbon_savings', 0) for r in recommendations)
        total_cost = sum(r.get('price_difference', 0) for r in recommendations)
        avg_improvement = sum(r.get('sustainability_improvement', 0) for r in recommendations) / len(recommendations)
        
        return {
            'total_carbon_savings': round(total_carbon, 2),
            'total_cost_savings': round(abs(total_cost), 2),
            'avg_sustainability_improvement': round(avg_improvement, 2),
            'recommendation_count': len(recommendations)
        }

# Made with Bob
