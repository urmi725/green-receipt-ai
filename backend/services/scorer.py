"""
Sustainability Scorer - Calculate environmental impact scores
"""
from typing import Dict, List
import math

class SustainabilityScorer:
    """Calculate sustainability scores for products and receipts"""
    
    def __init__(self):
        """Initialize scorer with weights and criteria"""
        self.weights = {
            'carbon_footprint': 0.3,
            'packaging': 0.25,
            'local_sourcing': 0.2,
            'organic': 0.15,
            'recyclability': 0.1
        }
        
        # Carbon footprint data (kg CO2 per kg of product)
        self.carbon_data = {
            'Fruits & Vegetables': 0.5,
            'Meat & Seafood': 6.0,
            'Dairy & Eggs': 2.5,
            'Bakery': 0.8,
            'Beverages': 1.0,
            'Snacks': 1.5,
            'Frozen Foods': 2.0,
            'Canned Goods': 1.2,
            'Condiments & Sauces': 0.9,
            'Grains & Pasta': 0.6,
            'Personal Care': 1.8,
            'Household Cleaning': 2.2,
            'Paper Products': 3.0,
            'Other': 1.5
        }
    
    def calculate_score(self, products: List[Dict]) -> Dict:
        """
        Calculate overall sustainability score for a list of products
        Args:
            products: List of product dictionaries with category info
        Returns:
            Dictionary with scores and breakdown
        """
        if not products:
            return self._empty_score()
        
        # Calculate individual component scores
        carbon_score = self._calculate_carbon_score(products)
        packaging_score = self._calculate_packaging_score(products)
        sourcing_score = self._calculate_sourcing_score(products)
        organic_score = self._calculate_organic_score(products)
        recyclability_score = self._calculate_recyclability_score(products)
        
        # Calculate weighted overall score
        overall_score = (
            carbon_score * self.weights['carbon_footprint'] +
            packaging_score * self.weights['packaging'] +
            sourcing_score * self.weights['local_sourcing'] +
            organic_score * self.weights['organic'] +
            recyclability_score * self.weights['recyclability']
        )
        
        # Calculate Green Swap Score (potential improvement)
        green_swap_score = self._calculate_green_swap_score(products, overall_score)
        
        # Get grade
        grade = self._get_grade(overall_score)
        
        return {
            'overall_score': round(overall_score, 2),
            'grade': grade,
            'carbon_score': round(carbon_score, 2),
            'packaging_score': round(packaging_score, 2),
            'sourcing_score': round(sourcing_score, 2),
            'organic_score': round(organic_score, 2),
            'recyclability_score': round(recyclability_score, 2),
            'green_swap_score': round(green_swap_score, 2),
            'breakdown': {
                'carbon_footprint': {
                    'score': round(carbon_score, 2),
                    'weight': self.weights['carbon_footprint'],
                    'contribution': round(carbon_score * self.weights['carbon_footprint'], 2)
                },
                'packaging': {
                    'score': round(packaging_score, 2),
                    'weight': self.weights['packaging'],
                    'contribution': round(packaging_score * self.weights['packaging'], 2)
                },
                'local_sourcing': {
                    'score': round(sourcing_score, 2),
                    'weight': self.weights['local_sourcing'],
                    'contribution': round(sourcing_score * self.weights['local_sourcing'], 2)
                },
                'organic': {
                    'score': round(organic_score, 2),
                    'weight': self.weights['organic'],
                    'contribution': round(organic_score * self.weights['organic'], 2)
                },
                'recyclability': {
                    'score': round(recyclability_score, 2),
                    'weight': self.weights['recyclability'],
                    'contribution': round(recyclability_score * self.weights['recyclability'], 2)
                }
            },
            'total_carbon_kg': round(self._calculate_total_carbon(products), 2),
            'recommendations_count': len([p for p in products if self._needs_improvement(p)])
        }
    
    def _calculate_carbon_score(self, products: List[Dict]) -> float:
        """Calculate carbon footprint score (0-100, higher is better)"""
        total_carbon = 0
        for product in products:
            category = product.get('category', 'Other')
            carbon_per_kg = self.carbon_data.get(category, 1.5)
            # Assume 0.5kg per product if weight not specified
            weight = product.get('weight', 0.5)
            total_carbon += carbon_per_kg * weight
        
        # Average carbon per product
        avg_carbon = total_carbon / len(products) if products else 0
        
        # Convert to score (lower carbon = higher score)
        # Using exponential decay: score = 100 * e^(-carbon/3)
        score = 100 * math.exp(-avg_carbon / 3)
        return min(100, max(0, score))
    
    def _calculate_packaging_score(self, products: List[Dict]) -> float:
        """Calculate packaging sustainability score"""
        # Default scoring based on category
        packaging_scores = {
            'Fruits & Vegetables': 90,  # Often minimal packaging
            'Meat & Seafood': 40,       # Heavy plastic packaging
            'Dairy & Eggs': 50,         # Mixed packaging
            'Bakery': 60,               # Paper bags common
            'Beverages': 45,            # Bottles and cans
            'Snacks': 30,               # Heavy plastic packaging
            'Frozen Foods': 35,         # Plastic packaging
            'Canned Goods': 55,         # Recyclable cans
            'Condiments & Sauces': 50,  # Glass/plastic bottles
            'Grains & Pasta': 65,       # Paper/cardboard
            'Personal Care': 40,        # Plastic bottles
            'Household Cleaning': 35,   # Plastic bottles
            'Paper Products': 70,       # Paper packaging
            'Other': 50
        }
        
        total_score = 0
        for product in products:
            category = product.get('category', 'Other')
            total_score += packaging_scores.get(category, 50)
        
        return total_score / len(products) if products else 50
    
    def _calculate_sourcing_score(self, products: List[Dict]) -> float:
        """Calculate local sourcing score"""
        local_count = sum(1 for p in products if p.get('local_sourcing', False))
        return (local_count / len(products)) * 100 if products else 0
    
    def _calculate_organic_score(self, products: List[Dict]) -> float:
        """Calculate organic products score"""
        organic_count = sum(1 for p in products if p.get('organic', False))
        return (organic_count / len(products)) * 100 if products else 0
    
    def _calculate_recyclability_score(self, products: List[Dict]) -> float:
        """Calculate recyclability score"""
        recyclable_count = sum(1 for p in products if p.get('recyclable', False))
        return (recyclable_count / len(products)) * 100 if products else 0
    
    def _calculate_total_carbon(self, products: List[Dict]) -> float:
        """Calculate total carbon footprint in kg CO2"""
        total = 0
        for product in products:
            category = product.get('category', 'Other')
            carbon_per_kg = self.carbon_data.get(category, 1.5)
            weight = product.get('weight', 0.5)
            total += carbon_per_kg * weight
        return total
    
    def _calculate_green_swap_score(self, products: List[Dict], current_score: float) -> float:
        """
        Calculate potential improvement score if green alternatives are used
        This is the unique "Green Swap Score" feature
        """
        # Estimate potential improvement
        # Products with low scores have higher improvement potential
        improvement_potential = 0
        
        for product in products:
            category = product.get('category', 'Other')
            # High carbon categories have more improvement potential
            if category in ['Meat & Seafood', 'Paper Products', 'Household Cleaning']:
                improvement_potential += 30
            elif category in ['Frozen Foods', 'Snacks', 'Personal Care']:
                improvement_potential += 20
            else:
                improvement_potential += 10
        
        avg_improvement = improvement_potential / len(products) if products else 0
        
        # Potential score if all recommendations are followed
        potential_score = min(100, current_score + avg_improvement)
        
        # Green Swap Score is the percentage improvement possible
        return ((potential_score - current_score) / (100 - current_score)) * 100 if current_score < 100 else 0
    
    def _needs_improvement(self, product: Dict) -> bool:
        """Check if product needs sustainability improvement"""
        category = product.get('category', 'Other')
        # Categories with high environmental impact
        high_impact = ['Meat & Seafood', 'Paper Products', 'Household Cleaning', 
                      'Frozen Foods', 'Personal Care']
        return category in high_impact
    
    def _get_grade(self, score: float) -> str:
        """Convert score to letter grade"""
        if score >= 90:
            return 'A'
        elif score >= 80:
            return 'B'
        elif score >= 70:
            return 'C'
        elif score >= 60:
            return 'D'
        else:
            return 'F'
    
    def _empty_score(self) -> Dict:
        """Return empty score structure"""
        return {
            'overall_score': 0,
            'grade': 'F',
            'carbon_score': 0,
            'packaging_score': 0,
            'sourcing_score': 0,
            'organic_score': 0,
            'recyclability_score': 0,
            'green_swap_score': 0,
            'breakdown': {},
            'total_carbon_kg': 0,
            'recommendations_count': 0
        }
    
    def get_insights(self, score_data: Dict) -> List[str]:
        """
        Generate human-readable insights from score data
        Args:
            score_data: Score dictionary from calculate_score
        Returns:
            List of insight strings
        """
        insights = []
        
        overall = score_data['overall_score']
        grade = score_data['grade']
        
        # Overall assessment
        if overall >= 80:
            insights.append(f"Excellent! Your receipt scores {grade} with {overall:.1f}/100 points.")
        elif overall >= 60:
            insights.append(f"Good effort! Your receipt scores {grade} with {overall:.1f}/100 points.")
        else:
            insights.append(f"Room for improvement. Your receipt scores {grade} with {overall:.1f}/100 points.")
        
        # Carbon footprint
        carbon_kg = score_data['total_carbon_kg']
        insights.append(f"Total carbon footprint: {carbon_kg:.2f} kg CO2")
        
        # Green Swap Score
        swap_score = score_data['green_swap_score']
        if swap_score > 20:
            insights.append(f"🌱 Green Swap Score: {swap_score:.1f}% - High potential for eco-friendly swaps!")
        elif swap_score > 10:
            insights.append(f"🌱 Green Swap Score: {swap_score:.1f}% - Moderate improvement possible")
        else:
            insights.append(f"🌱 Green Swap Score: {swap_score:.1f}% - You're already doing great!")
        
        # Specific recommendations
        if score_data['carbon_score'] < 60:
            insights.append("💡 Consider plant-based alternatives to reduce carbon footprint")
        
        if score_data['packaging_score'] < 60:
            insights.append("💡 Look for products with minimal or recyclable packaging")
        
        if score_data['sourcing_score'] < 40:
            insights.append("💡 Choose locally sourced products when possible")
        
        return insights

# Made with Bob
