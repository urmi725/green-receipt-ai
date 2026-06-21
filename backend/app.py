"""
Green Receipt AI - Main Flask Application
Analyzes receipts and provides sustainability insights
"""
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
import os
from pathlib import Path
from datetime import datetime

from config import config
from models.database import db, Receipt, Product, Analysis
from services.ocr_service import OCRService
from services.classifier import ProductClassifier
from services.scorer import SustainabilityScorer
from services.recommender import GreenRecommender

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(config['development'])

# Initialize extensions
CORS(app)
db.init_app(app)

# Initialize services
ocr_service = OCRService()
classifier = ProductClassifier()
scorer = SustainabilityScorer()
recommender = GreenRecommender()

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def index():
    """Health check endpoint"""
    return jsonify({
        'status': 'success',
        'message': 'Green Receipt AI API is running',
        'version': '1.0.0'
    })

@app.route('/api/upload', methods=['POST'])
def upload_receipt():
    """
    Upload and process a receipt image
    Returns: OCR text, products, sustainability score, and recommendations
    """
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type'}), 400
        
        # Save file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Process receipt
        # Step 1: OCR - Extract text from image
        ocr_result = ocr_service.extract_text(filepath)
        
        # Step 2: Parse - Extract products and prices
        products_data = ocr_service.parse_receipt(ocr_result['text'])
        
        # Step 3: Classify - Categorize products
        classified_products = []
        for product in products_data:
            category = classifier.classify_product(product['name'])
            product['category'] = category
            classified_products.append(product)
        
        # Step 4: Score - Calculate sustainability score
        sustainability_score = scorer.calculate_score(classified_products)
        
        # Step 5: Recommend - Get green alternatives
        recommendations = recommender.get_recommendations(classified_products)
        
        # Step 6: Save to database
        receipt = Receipt(
            filename=filename,
            upload_date=datetime.now(),
            total_items=len(classified_products),
            sustainability_score=sustainability_score['overall_score']
        )
        db.session.add(receipt)
        db.session.commit()
        
        # Save products
        for product_data in classified_products:
            product = Product(
                receipt_id=receipt.id,
                name=product_data['name'],
                category=product_data['category'],
                price=product_data.get('price', 0.0)
            )
            db.session.add(product)
        
        db.session.commit()
        
        # Clean up uploaded file (optional)
        # os.remove(filepath)
        
        return jsonify({
            'status': 'success',
            'receipt_id': receipt.id,
            'ocr_confidence': ocr_result.get('confidence', 0),
            'products': classified_products,
            'sustainability_score': sustainability_score,
            'recommendations': recommendations,
            'green_swap_score': sustainability_score.get('green_swap_score', 0)
        })
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/receipts', methods=['GET'])
def get_receipts():
    """Get all receipts history"""
    try:
        receipts = Receipt.query.order_by(Receipt.upload_date.desc()).all()
        return jsonify({
            'status': 'success',
            'receipts': [receipt.to_dict() for receipt in receipts]
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/receipts/<int:receipt_id>', methods=['GET'])
def get_receipt(receipt_id):
    """Get specific receipt details"""
    try:
        receipt = Receipt.query.get_or_404(receipt_id)
        products = Product.query.filter_by(receipt_id=receipt_id).all()
        
        return jsonify({
            'status': 'success',
            'receipt': receipt.to_dict(),
            'products': [product.to_dict() for product in products]
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/stats', methods=['GET'])
def get_statistics():
    """Get overall sustainability statistics"""
    try:
        total_receipts = Receipt.query.count()
        total_products = Product.query.count()
        avg_score = db.session.query(db.func.avg(Receipt.sustainability_score)).scalar() or 0
        
        return jsonify({
            'status': 'success',
            'statistics': {
                'total_receipts': total_receipts,
                'total_products': total_products,
                'average_sustainability_score': round(avg_score, 2),
                'total_co2_saved': round(avg_score * total_receipts * 0.5, 2)  # Estimated
            }
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    db.session.rollback()
    return jsonify({'error': 'Internal server error'}), 500

# Create database tables
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

# Made with Bob
