/**
 * Green Receipt AI - Main Application Logic
 */

// Global state
let currentReceipt = null;
let analysisResults = null;

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
});

/**
 * Initialize application
 */
function initializeApp() {
    setupEventListeners();
    setupNavigation();
    loadStatistics();
    checkBackendHealth();
}

/**
 * Setup event listeners
 */
function setupEventListeners() {
    // File input
    const fileInput = document.getElementById('fileInput');
    const uploadArea = document.getElementById('uploadArea');

    fileInput.addEventListener('change', handleFileSelect);

    // Drag and drop
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);
    uploadArea.addEventListener('click', () => fileInput.click());
}

/**
 * Setup navigation
 */
function setupNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const target = link.getAttribute('href').substring(1);
            navigateToSection(target);
            
            // Update active link
            navLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');
        });
    });
}

/**
 * Navigate to section
 */
function navigateToSection(sectionId) {
    // Hide all sections
    document.querySelectorAll('.section').forEach(section => {
        section.style.display = 'none';
    });

    // Show target section
    const targetSection = document.getElementById(sectionId);
    if (targetSection) {
        targetSection.style.display = 'block';
        targetSection.scrollIntoView({ behavior: 'smooth' });
    }

    // Load section-specific data
    if (sectionId === 'history') {
        loadHistory();
    } else if (sectionId === 'stats') {
        loadDetailedStats();
    }
}

/**
 * Handle file selection
 */
async function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) {
        await processFile(file);
    }
}

/**
 * Handle drag over
 */
function handleDragOver(event) {
    event.preventDefault();
    event.currentTarget.classList.add('drag-over');
}

/**
 * Handle drag leave
 */
function handleDragLeave(event) {
    event.currentTarget.classList.remove('drag-over');
}

/**
 * Handle file drop
 */
async function handleDrop(event) {
    event.preventDefault();
    event.currentTarget.classList.remove('drag-over');
    
    const file = event.dataTransfer.files[0];
    if (file) {
        await processFile(file);
    }
}

/**
 * Process uploaded file
 */
async function processFile(file) {
    // Validate file
    if (!validateFile(file)) {
        showError('Invalid file type or size. Please upload an image (JPG, PNG) or PDF under 16MB.');
        return;
    }

    // Show preview
    showPreview(file);

    // Show loading
    showLoading(true);

    try {
        // Upload and analyze
        const results = await API.uploadReceipt(file);
        
        if (results.status === 'success') {
            analysisResults = results;
            displayResults(results);
            showLoading(false);
            
            // Navigate to results
            document.getElementById('results').style.display = 'block';
            document.getElementById('results').scrollIntoView({ behavior: 'smooth' });
        } else {
            throw new Error(results.message || 'Analysis failed');
        }
    } catch (error) {
        showLoading(false);
        showError(`Error analyzing receipt: ${error.message}`);
    }
}

/**
 * Validate file
 */
function validateFile(file) {
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'application/pdf'];
    const maxSize = 16 * 1024 * 1024; // 16MB

    return validTypes.includes(file.type) && file.size <= maxSize;
}

/**
 * Show file preview
 */
function showPreview(file) {
    const previewSection = document.getElementById('previewSection');
    const previewImage = document.getElementById('previewImage');

    if (file.type.startsWith('image/')) {
        const reader = new FileReader();
        reader.onload = (e) => {
            previewImage.src = e.target.result;
            previewSection.style.display = 'block';
        };
        reader.readAsDataURL(file);
    }
}

/**
 * Show/hide loading indicator
 */
function showLoading(show) {
    const loadingIndicator = document.getElementById('loadingIndicator');
    loadingIndicator.style.display = show ? 'block' : 'none';
}

/**
 * Display analysis results
 */
function displayResults(results) {
    displayScore(results.sustainability_score);
    displayProducts(results.products);
    displayRecommendations(results.recommendations);
    displayImpact(results.sustainability_score);
}

/**
 * Display sustainability score
 */
function displayScore(scoreData) {
    // Overall score
    const overallScore = scoreData.overall_score;
    const grade = scoreData.grade;
    
    document.getElementById('overallScore').textContent = Math.round(overallScore);
    document.getElementById('scoreGrade').textContent = grade;
    
    // Animate score circle
    const circumference = 2 * Math.PI * 90;
    const offset = circumference - (overallScore / 100) * circumference;
    document.getElementById('scoreCircle').style.strokeDashoffset = offset;
    
    // Set color based on score
    const scoreCircle = document.getElementById('scoreCircle');
    if (overallScore >= 80) {
        scoreCircle.style.stroke = '#2ecc71';
    } else if (overallScore >= 60) {
        scoreCircle.style.stroke = '#f39c12';
    } else {
        scoreCircle.style.stroke = '#e74c3c';
    }
    
    // Green Swap Score
    document.getElementById('greenSwapScore').textContent = 
        `${Math.round(scoreData.green_swap_score)}%`;
    
    // Score description
    const descriptions = {
        'A': 'Excellent! Your shopping is highly sustainable.',
        'B': 'Great job! You\'re making eco-friendly choices.',
        'C': 'Good effort! Room for improvement.',
        'D': 'Fair. Consider more sustainable alternatives.',
        'F': 'Needs improvement. Let\'s make better choices!'
    };
    document.getElementById('scoreDescription').textContent = descriptions[grade];
    
    // Breakdown scores
    displayBreakdownScore('carbon', scoreData.carbon_score);
    displayBreakdownScore('packaging', scoreData.packaging_score);
    displayBreakdownScore('sourcing', scoreData.sourcing_score);
    displayBreakdownScore('organic', scoreData.organic_score);
}

/**
 * Display breakdown score
 */
function displayBreakdownScore(type, score) {
    const scoreElement = document.getElementById(`${type}Score`);
    const progressElement = document.getElementById(`${type}Progress`);
    
    if (scoreElement && progressElement) {
        scoreElement.textContent = `${Math.round(score)}/100`;
        progressElement.style.width = `${score}%`;
    }
}

/**
 * Display products
 */
function displayProducts(products) {
    const productsList = document.getElementById('productsList');
    productsList.innerHTML = '';
    
    if (!products || products.length === 0) {
        productsList.innerHTML = '<p>No products found.</p>';
        return;
    }
    
    products.forEach(product => {
        const productItem = document.createElement('div');
        productItem.className = 'product-item';
        productItem.innerHTML = `
            <div class="product-info">
                <div class="product-name">${product.name}</div>
                <div class="product-category">
                    <i class="fas fa-tag"></i> ${product.category || 'Uncategorized'}
                </div>
            </div>
            <div class="product-price">$${product.price.toFixed(2)}</div>
        `;
        productsList.appendChild(productItem);
    });
}

/**
 * Display recommendations
 */
function displayRecommendations(recommendations) {
    const recommendationsList = document.getElementById('recommendationsList');
    recommendationsList.innerHTML = '';
    
    if (!recommendations || recommendations.length === 0) {
        recommendationsList.innerHTML = '<p>No recommendations available at this time.</p>';
        return;
    }
    
    recommendations.forEach(rec => {
        const recCard = document.createElement('div');
        recCard.className = 'recommendation-card';
        recCard.innerHTML = `
            <div class="recommendation-header">
                <div class="recommendation-content">
                    <h4>Switch to Eco-Friendly Alternative</h4>
                    <div class="recommendation-arrow">
                        <span>${rec.original_product}</span>
                        <i class="fas fa-arrow-right"></i>
                        <span><strong>${rec.alternative_product}</strong></span>
                    </div>
                    <p>${rec.reason}</p>
                </div>
                <div class="recommendation-badge">
                    +${rec.sustainability_improvement}% Better
                </div>
            </div>
            <div class="recommendation-details">
                <div class="detail-item">
                    <i class="fas fa-leaf"></i>
                    <span>${rec.carbon_savings.toFixed(1)} kg CO₂ saved</span>
                </div>
                <div class="detail-item">
                    <i class="fas fa-dollar-sign"></i>
                    <span>${rec.price_difference >= 0 ? '+' : ''}$${rec.price_difference.toFixed(2)}</span>
                </div>
                <div class="detail-item">
                    <i class="fas fa-store"></i>
                    <span>${rec.availability}</span>
                </div>
            </div>
        `;
        recommendationsList.appendChild(recCard);
    });
}

/**
 * Display environmental impact
 */
function displayImpact(scoreData) {
    const totalCarbon = scoreData.total_carbon_kg || 0;
    const treesNeeded = Math.ceil(totalCarbon / 21); // 1 tree absorbs ~21kg CO2/year
    const potentialSavings = (scoreData.green_swap_score / 100) * totalCarbon * 2; // Estimated
    
    document.getElementById('totalCarbon').textContent = `${totalCarbon.toFixed(2)} kg`;
    document.getElementById('treesEquivalent').textContent = treesNeeded;
    document.getElementById('potentialSavings').textContent = `$${potentialSavings.toFixed(2)}`;
}

/**
 * Load statistics
 */
async function loadStatistics() {
    try {
        const stats = await API.getStatistics();
        
        if (stats.status === 'success') {
            const data = stats.statistics;
            document.getElementById('total-receipts').textContent = data.total_receipts || 0;
            document.getElementById('avg-score').textContent = data.average_sustainability_score || 0;
            document.getElementById('co2-saved').textContent = `${data.total_co2_saved || 0} kg`;
        }
    } catch (error) {
        console.error('Error loading statistics:', error);
    }
}

/**
 * Load receipt history
 */
async function loadHistory() {
    try {
        const response = await API.getReceipts();
        
        if (response.status === 'success') {
            displayHistory(response.receipts);
        }
    } catch (error) {
        console.error('Error loading history:', error);
        showError('Failed to load receipt history');
    }
}

/**
 * Display history
 */
function displayHistory(receipts) {
    const historyList = document.getElementById('historyList');
    historyList.innerHTML = '';
    
    if (!receipts || receipts.length === 0) {
        historyList.innerHTML = '<p>No receipts yet. Upload your first receipt to get started!</p>';
        return;
    }
    
    receipts.forEach(receipt => {
        const historyItem = document.createElement('div');
        historyItem.className = 'history-item';
        historyItem.innerHTML = `
            <div class="history-icon">
                <i class="fas fa-receipt"></i>
            </div>
            <div class="history-info">
                <h4>${receipt.store_name || 'Receipt'}</h4>
                <p>${new Date(receipt.upload_date).toLocaleDateString()}</p>
                <p>${receipt.total_items} items</p>
            </div>
            <div class="history-score">${Math.round(receipt.sustainability_score)}</div>
        `;
        historyItem.addEventListener('click', () => viewReceipt(receipt.id));
        historyList.appendChild(historyItem);
    });
}

/**
 * View specific receipt
 */
async function viewReceipt(receiptId) {
    try {
        const response = await API.getReceipt(receiptId);
        
        if (response.status === 'success') {
            // Display receipt details
            console.log('Receipt details:', response);
            // TODO: Implement detailed view
        }
    } catch (error) {
        console.error('Error viewing receipt:', error);
    }
}

/**
 * Load detailed statistics
 */
function loadDetailedStats() {
    // TODO: Implement charts using Chart.js or similar
    console.log('Loading detailed statistics...');
}

/**
 * Download report
 */
function downloadReport() {
    if (!analysisResults) {
        showError('No analysis results to download');
        return;
    }
    
    // Create report content
    const report = generateReport(analysisResults);
    
    // Create blob and download
    const blob = new Blob([report], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `green-receipt-report-${Date.now()}.txt`;
    a.click();
    URL.revokeObjectURL(url);
}

/**
 * Generate report text
 */
function generateReport(results) {
    const score = results.sustainability_score;
    let report = '=== GREEN RECEIPT AI - SUSTAINABILITY REPORT ===\n\n';
    report += `Date: ${new Date().toLocaleDateString()}\n\n`;
    report += `OVERALL SCORE: ${Math.round(score.overall_score)}/100 (Grade ${score.grade})\n`;
    report += `Green Swap Score: ${Math.round(score.green_swap_score)}%\n\n`;
    report += `BREAKDOWN:\n`;
    report += `- Carbon Footprint: ${Math.round(score.carbon_score)}/100\n`;
    report += `- Packaging: ${Math.round(score.packaging_score)}/100\n`;
    report += `- Local Sourcing: ${Math.round(score.sourcing_score)}/100\n`;
    report += `- Organic: ${Math.round(score.organic_score)}/100\n\n`;
    report += `PRODUCTS (${results.products.length}):\n`;
    results.products.forEach((p, i) => {
        report += `${i + 1}. ${p.name} - $${p.price.toFixed(2)} (${p.category})\n`;
    });
    report += `\nRECOMMENDATIONS (${results.recommendations.length}):\n`;
    results.recommendations.forEach((r, i) => {
        report += `${i + 1}. ${r.original_product} → ${r.alternative_product}\n`;
        report += `   ${r.reason}\n`;
        report += `   Saves ${r.carbon_savings.toFixed(1)} kg CO₂\n\n`;
    });
    return report;
}

/**
 * Share results
 */
function shareResults() {
    if (!analysisResults) {
        showError('No results to share');
        return;
    }
    
    const score = analysisResults.sustainability_score;
    const text = `I just analyzed my shopping receipt with Green Receipt AI! 🌱\n\nSustainability Score: ${Math.round(score.overall_score)}/100 (Grade ${score.grade})\nGreen Swap Score: ${Math.round(score.green_swap_score)}%\n\nJoin me in making sustainable shopping choices!`;
    
    if (navigator.share) {
        navigator.share({
            title: 'Green Receipt AI Results',
            text: text
        }).catch(err => console.log('Error sharing:', err));
    } else {
        // Fallback: copy to clipboard
        navigator.clipboard.writeText(text).then(() => {
            alert('Results copied to clipboard!');
        });
    }
}

/**
 * Reset upload
 */
function resetUpload() {
    document.getElementById('fileInput').value = '';
    document.getElementById('previewSection').style.display = 'none';
    document.getElementById('results').style.display = 'none';
    document.getElementById('upload').scrollIntoView({ behavior: 'smooth' });
    analysisResults = null;
}

/**
 * Show error message
 */
function showError(message) {
    alert(message); // TODO: Implement better error UI
}

/**
 * Check backend health
 */
async function checkBackendHealth() {
    try {
        await API.checkHealth();
        console.log('Backend is healthy');
    } catch (error) {
        console.warn('Backend may not be running:', error);
    }
}

// Made with Bob
