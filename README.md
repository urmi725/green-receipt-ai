# 🌱 Green Receipt AI

**Transform Your Shopping Habits with AI-Powered Sustainability Insights**

Green Receipt AI is an innovative application that analyzes your shopping receipts using OCR and AI to provide sustainability scores, environmental impact assessments, and eco-friendly product recommendations.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🎯 Features

- **📸 Smart OCR**: Upload receipt images and extract product information automatically
- **🤖 AI Classification**: Intelligent product categorization using machine learning
- **📊 Sustainability Scoring**: Comprehensive environmental impact analysis
- **💡 Green Alternatives**: AI-powered recommendations for eco-friendly products
- **🌟 Green Swap Score**: Unique metric showing improvement potential
- **📈 Impact Tracking**: Monitor your environmental footprint over time
- **🎨 Beautiful UI**: Modern, responsive interface with real-time visualizations

## 🏗️ Architecture

```
green-receipt-ai/
├── backend/              # Flask API server
│   ├── app.py           # Main application
│   ├── config.py        # Configuration
│   ├── models/          # Database models
│   ├── services/        # Business logic
│   │   ├── ocr_service.py
│   │   ├── classifier.py
│   │   ├── scorer.py
│   │   └── recommender.py
│   └── utils/           # Helper functions
├── frontend/            # Web interface
│   ├── index.html
│   ├── css/
│   └── js/
├── data/                # Product databases
└── database/            # SQLite database
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Tesseract OCR (for image processing)
- pip (Python package manager)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/green-receipt-ai.git
cd green-receipt-ai
```

2. **Create virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

3. **Install dependencies**
```bash
cd backend
pip install -r requirements.txt
```

4. **Install Tesseract OCR**

**Windows:**
- Download from: https://github.com/UB-Mannheim/tesseract/wiki
- Install to: `C:\Program Files\Tesseract-OCR\`

**macOS:**
```bash
brew install tesseract
```

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

5. **Set up environment variables** (Optional)
```bash
# Create .env file in backend directory
OPENAI_API_KEY=your_openai_key_here  # For LLM recommendations
GOOGLE_VISION_API_KEY=your_google_key  # For Google Vision OCR
```

### Running the Application

1. **Start the backend server**
```bash
cd backend
python app.py
```
Server will run on `http://localhost:5000`

2. **Open the frontend**
```bash
# Open frontend/index.html in your browser
# Or use a simple HTTP server:
cd frontend
python -m http.server 8000
```
Frontend will be available at `http://localhost:8000`

## 📖 Usage

### 1. Upload Receipt
- Click "Choose File" or drag & drop your receipt image
- Supported formats: JPG, PNG, PDF (max 16MB)

### 2. View Analysis
- **Sustainability Score**: Overall environmental rating (0-100)
- **Green Swap Score**: Potential improvement percentage
- **Breakdown**: Detailed scores for carbon, packaging, sourcing, etc.

### 3. Explore Recommendations
- View eco-friendly alternatives for your products
- See carbon savings and price differences
- Get availability information

### 4. Track Progress
- View receipt history
- Monitor sustainability trends
- Track total environmental impact

## 🔧 Configuration

Edit `backend/config.py` to customize:

```python
# OCR Engine
OCR_ENGINE = 'tesseract'  # Options: 'tesseract', 'google_vision', 'easyocr'

# Scoring Weights
SCORING_WEIGHTS = {
    'carbon_footprint': 0.3,
    'packaging': 0.25,
    'local_sourcing': 0.2,
    'organic': 0.15,
    'recyclability': 0.1
}

# LLM Configuration
LLM_MODEL = 'gpt-3.5-turbo'
```

## 📊 API Endpoints

### Upload Receipt
```http
POST /api/upload
Content-Type: multipart/form-data

Response:
{
  "status": "success",
  "receipt_id": 1,
  "products": [...],
  "sustainability_score": {...},
  "recommendations": [...]
}
```

### Get Receipts
```http
GET /api/receipts

Response:
{
  "status": "success",
  "receipts": [...]
}
```

### Get Statistics
```http
GET /api/stats

Response:
{
  "status": "success",
  "statistics": {
    "total_receipts": 10,
    "average_sustainability_score": 72.5,
    "total_co2_saved": 15.3
  }
}
```

## 🧪 Testing

```bash
# Run tests
cd backend
pytest

# Run with coverage
pytest --cov=. --cov-report=html
```

## 🌍 Sustainability Scoring

Our scoring algorithm evaluates products across five dimensions:

1. **Carbon Footprint (30%)**: Production and transport emissions
2. **Packaging (25%)**: Environmental impact of packaging materials
3. **Local Sourcing (20%)**: Distance from production to consumer
4. **Organic (15%)**: Sustainable farming practices
5. **Recyclability (10%)**: End-of-life disposal options

### Grade Scale
- **A (90-100)**: Excellent sustainability
- **B (80-89)**: Very good choices
- **C (70-79)**: Good with room for improvement
- **D (60-69)**: Fair, consider alternatives
- **F (<60)**: Needs significant improvement

## 🎨 Green Swap Score

Our unique **Green Swap Score** shows the potential improvement if you switch to recommended eco-friendly alternatives:

```
Green Swap Score = (Potential Score - Current Score) / (100 - Current Score) × 100%
```

Higher scores indicate greater opportunity for positive environmental impact!

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **UN SDGs**: Aligned with SDG 12 (Responsible Consumption) and SDG 13 (Climate Action)
- **Tesseract OCR**: Open-source OCR engine
- **OpenAI**: GPT models for intelligent recommendations
- **Flask**: Lightweight web framework
- **Community**: All contributors and users

## 📧 Contact

- **Project Link**: [https://github.com/yourusername/green-receipt-ai](https://github.com/yourusername/green-receipt-ai)
- **Issues**: [https://github.com/yourusername/green-receipt-ai/issues](https://github.com/yourusername/green-receipt-ai/issues)

## 🗺️ Roadmap

- [ ] Mobile app (iOS/Android)
- [ ] Barcode scanning
- [ ] Social sharing features
- [ ] Gamification and challenges
- [ ] Integration with shopping apps
- [ ] Multi-language support
- [ ] Carbon offset marketplace
- [ ] Community recommendations

## 📈 Project Status

**Current Version**: 1.0.0  
**Status**: Active Development  
**Last Updated**: January 2024

---

Made with 💚 for a sustainable future

**#SustainableShopping #AI4Good #ClimateAction #SDG12 #SDG13**