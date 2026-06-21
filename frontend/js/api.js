/**
 * API Module - Handle all backend communication
 */

const API_BASE_URL = 'http://localhost:5000/api';

class API {
    /**
     * Upload receipt and get analysis
     * @param {File} file - Receipt image file
     * @returns {Promise} Analysis results
     */
    static async uploadReceipt(file) {
        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch(`${API_BASE_URL}/upload`, {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            return data;
        } catch (error) {
            console.error('Upload error:', error);
            throw error;
        }
    }

    /**
     * Get all receipts history
     * @returns {Promise} List of receipts
     */
    static async getReceipts() {
        try {
            const response = await fetch(`${API_BASE_URL}/receipts`);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            return data;
        } catch (error) {
            console.error('Get receipts error:', error);
            throw error;
        }
    }

    /**
     * Get specific receipt details
     * @param {number} receiptId - Receipt ID
     * @returns {Promise} Receipt details
     */
    static async getReceipt(receiptId) {
        try {
            const response = await fetch(`${API_BASE_URL}/receipts/${receiptId}`);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            return data;
        } catch (error) {
            console.error('Get receipt error:', error);
            throw error;
        }
    }

    /**
     * Get overall statistics
     * @returns {Promise} Statistics data
     */
    static async getStatistics() {
        try {
            const response = await fetch(`${API_BASE_URL}/stats`);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            return data;
        } catch (error) {
            console.error('Get statistics error:', error);
            throw error;
        }
    }

    /**
     * Check API health
     * @returns {Promise} Health status
     */
    static async checkHealth() {
        try {
            const response = await fetch(`${API_BASE_URL.replace('/api', '')}/`);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            return data;
        } catch (error) {
            console.error('Health check error:', error);
            throw error;
        }
    }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = API;
}

// Made with Bob
