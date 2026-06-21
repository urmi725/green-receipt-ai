"""
Database models for Green Receipt AI
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Receipt(db.Model):
    """Receipt model - stores uploaded receipt information"""
    __tablename__ = 'receipts'
    
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)
    total_items = db.Column(db.Integer, default=0)
    total_amount = db.Column(db.Float, default=0.0)
    sustainability_score = db.Column(db.Float, default=0.0)
    store_name = db.Column(db.String(100))
    
    # Relationships
    products = db.relationship('Product', backref='receipt', lazy=True, cascade='all, delete-orphan')
    analysis = db.relationship('Analysis', backref='receipt', uselist=False, cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert receipt to dictionary"""
        return {
            'id': self.id,
            'filename': self.filename,
            'upload_date': self.upload_date.isoformat() if self.upload_date else None,
            'total_items': self.total_items,
            'total_amount': self.total_amount,
            'sustainability_score': self.sustainability_score,
            'store_name': self.store_name
        }
    
    def __repr__(self):
        return f'<Receipt {self.id}: {self.filename}>'

class Product(db.Model):
    """Product model - stores individual products from receipts"""
    __tablename__ = 'products'
    
    id = db.Column(db.Integer, primary_key=True)
    receipt_id = db.Column(db.Integer, db.ForeignKey('receipts.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(100))
    price = db.Column(db.Float, default=0.0)
    quantity = db.Column(db.Integer, default=1)
    
    # Sustainability metrics
    carbon_footprint = db.Column(db.Float, default=0.0)
    packaging_score = db.Column(db.Float, default=0.0)
    local_sourcing = db.Column(db.Boolean, default=False)
    organic = db.Column(db.Boolean, default=False)
    recyclable = db.Column(db.Boolean, default=False)
    
    def to_dict(self):
        """Convert product to dictionary"""
        return {
            'id': self.id,
            'receipt_id': self.receipt_id,
            'name': self.name,
            'category': self.category,
            'price': self.price,
            'quantity': self.quantity,
            'carbon_footprint': self.carbon_footprint,
            'packaging_score': self.packaging_score,
            'local_sourcing': self.local_sourcing,
            'organic': self.organic,
            'recyclable': self.recyclable
        }
    
    def __repr__(self):
        return f'<Product {self.id}: {self.name}>'

class Analysis(db.Model):
    """Analysis model - stores detailed sustainability analysis"""
    __tablename__ = 'analyses'
    
    id = db.Column(db.Integer, primary_key=True)
    receipt_id = db.Column(db.Integer, db.ForeignKey('receipts.id'), nullable=False)
    analysis_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Overall scores
    overall_score = db.Column(db.Float, default=0.0)
    carbon_score = db.Column(db.Float, default=0.0)
    packaging_score = db.Column(db.Float, default=0.0)
    sourcing_score = db.Column(db.Float, default=0.0)
    
    # Metrics
    total_carbon_kg = db.Column(db.Float, default=0.0)
    plastic_items = db.Column(db.Integer, default=0)
    local_items = db.Column(db.Integer, default=0)
    organic_items = db.Column(db.Integer, default=0)
    
    # Recommendations
    recommendations = db.Column(db.Text)  # JSON string
    green_swap_score = db.Column(db.Float, default=0.0)
    potential_savings = db.Column(db.Float, default=0.0)
    
    def to_dict(self):
        """Convert analysis to dictionary"""
        return {
            'id': self.id,
            'receipt_id': self.receipt_id,
            'analysis_date': self.analysis_date.isoformat() if self.analysis_date else None,
            'overall_score': self.overall_score,
            'carbon_score': self.carbon_score,
            'packaging_score': self.packaging_score,
            'sourcing_score': self.sourcing_score,
            'total_carbon_kg': self.total_carbon_kg,
            'plastic_items': self.plastic_items,
            'local_items': self.local_items,
            'organic_items': self.organic_items,
            'green_swap_score': self.green_swap_score,
            'potential_savings': self.potential_savings
        }
    
    def __repr__(self):
        return f'<Analysis {self.id} for Receipt {self.receipt_id}>'

class GreenAlternative(db.Model):
    """Green Alternative model - stores eco-friendly product alternatives"""
    __tablename__ = 'green_alternatives'
    
    id = db.Column(db.Integer, primary_key=True)
    original_product = db.Column(db.String(200), nullable=False)
    alternative_product = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(100))
    sustainability_improvement = db.Column(db.Float, default=0.0)
    price_difference = db.Column(db.Float, default=0.0)
    availability = db.Column(db.String(100))
    description = db.Column(db.Text)
    
    def to_dict(self):
        """Convert alternative to dictionary"""
        return {
            'id': self.id,
            'original_product': self.original_product,
            'alternative_product': self.alternative_product,
            'category': self.category,
            'sustainability_improvement': self.sustainability_improvement,
            'price_difference': self.price_difference,
            'availability': self.availability,
            'description': self.description
        }
    
    def __repr__(self):
        return f'<GreenAlternative {self.id}: {self.original_product} -> {self.alternative_product}>'

# Made with Bob
