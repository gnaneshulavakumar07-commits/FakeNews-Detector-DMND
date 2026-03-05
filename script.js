/**
 * Fake News Detector - JavaScript Application
 * Handles API interactions, UI updates, and user interactions
 */

// Configuration
const API_BASE_URL = 'http://localhost:5000';
const PREDICTION_STORAGE_KEY = 'fake_news_predictions';

// ============================================
// INITIALIZATION
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    console.log('Application loaded');
    checkAPIHealth();
    setupEventListeners();
    loadLocalPredictions();
    setInterval(checkAPIHealth, 30000); // Check every 30 seconds
});

// ============================================
// EVENT LISTENERS
// ============================================

function setupEventListeners() {
    // Character count
    const newsInput = document.getElementById('newsInput');
    if (newsInput) {
        newsInput.addEventListener('input', updateCharCount);
    }

    // Navigation links
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const sectionId = this.getAttribute('href').substring(1);
            navigateToSection(sectionId);
        });
    });

    // Logo click
    document.querySelector('.logo').addEventListener('click', function() {
        navigateToSection('home');
    });
}

// ============================================
// NAVIGATION
// ============================================

function navigateToSection(sectionId) {
    // Hide all sections
    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
    });

    // Show selected section
    const section = document.getElementById(sectionId);
    if (section) {
        section.classList.add('active');
    }

    // Update nav links
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('href') === '#' + sectionId) {
            link.classList.add('active');
        }
    });

    // Scroll to top
    window.scrollTo(0, 0);
}

function scrollToSection(sectionId) {
    navigateToSection(sectionId);
}

// ============================================
// API HEALTH CHECK
// ============================================

async function checkAPIHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json'
            }
        });

        if (response.ok) {
            updateStatusIndicator(true);
            console.log('API is healthy');
        } else {
            updateStatusIndicator(false);
        }
    } catch (error) {
        updateStatusIndicator(false);
        console.error('Health check failed:', error);
    }
}

function updateStatusIndicator(isConnected) {
    const statusDot = document.getElementById('status-dot');
    const statusText = document.getElementById('status-text');

    if (isConnected) {
        statusDot.classList.remove('disconnected');
        statusDot.classList.add('connected');
        statusText.textContent = 'Connected';
    } else {
        statusDot.classList.remove('connected');
        statusDot.classList.add('disconnected');
        statusText.textContent = 'Disconnected';
    }
}

// ============================================
// CHARACTER COUNT
// ============================================

function updateCharCount() {
    const newsInput = document.getElementById('newsInput');
    const charCount = document.getElementById('charCount');
    const length = newsInput.value.length;

    charCount.textContent = `${length} / 5000 characters`;

    // Warn if approaching limit
    if (length > 4500) {
        charCount.style.color = 'var(--warning-color)';
    } else if (length > 4800) {
        charCount.style.color = 'var(--danger-color)';
    } else {
        charCount.style.color = 'var(--text-light)';
    }
}

// ============================================
// PREDICTION
// ============================================

async function predictNews() {
    const newsInput = document.getElementById('newsInput');
    const text = newsInput.value.trim();

    // Validation
    if (!text) {
        showError('Please enter some news text to analyze');
        return;
    }

    if (text.length < 10) {
        showError('Please enter at least 10 characters');
        return;
    }

    if (text.length > 5000) {
        showError('Text is too long (maximum 5000 characters)');
        return;
    }

    // Show loading
    showLoading(true);
    clearError();

    try {
        const response = await fetch(`${API_BASE_URL}/predict`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ text: text })
        });

        const data = await response.json();

        if (response.ok && data.status === 'success') {
            displayResult(text, data.prediction, data.confidence);
            savePredictionLocally(text, data.prediction, data.confidence);
        } else {
            showError(data.message || 'Prediction failed. Please try again.');
        }
    } catch (error) {
        console.error('Prediction error:', error);
        if (error.message.includes('Failed to fetch')) {
            showError('Cannot connect to API. Please ensure the Flask server is running on http://localhost:5000');
        } else {
            showError('An error occurred during prediction: ' + error.message);
        }
    } finally {
        showLoading(false);
    }
}

function displayResult(inputText, prediction, confidence) {
    const resultCard = document.getElementById('resultCard');
    const predictionResult = document.getElementById('predictionResult');
    const confidenceBar = document.getElementById('confidenceBar');
    const confidenceScore = document.getElementById('confidenceScore');
    const resultIcon = document.getElementById('resultIcon');
    const resultMessage = document.getElementById('resultMessage');

    // Update prediction
    predictionResult.textContent = prediction;
    predictionResult.className = 'prediction-result ' + (prediction.toLowerCase() === 'fake' ? 'fake' : 'real');

    // Update confidence
    const confidencePercent = Math.round(confidence * 100);
    confidenceBar.style.width = confidencePercent + '%';
    confidenceScore.textContent = confidencePercent + '%';

    // Update icon and message
    if (prediction.toLowerCase() === 'fake') {
        resultIcon.textContent = '⚠️';
        resultMessage.textContent = 'This article appears to be misinformation. Please verify with trusted sources before sharing.';
        resultMessage.style.background = '#fee2e2';
        resultMessage.style.borderColor = 'var(--danger-color)';
        resultMessage.style.color = '#991b1b';
    } else {
        resultIcon.textContent = '✅';
        resultMessage.textContent = 'This article appears to be legitimate based on our analysis. However, always verify important information from multiple trusted sources.';
        resultMessage.style.background = '#dcfce7';
        resultMessage.style.borderColor = 'var(--secondary-color)';
        resultMessage.style.color = '#166534';
    }

    // Show result card
    resultCard.classList.remove('hidden');

    // Scroll to result
    setTimeout(() => {
        resultCard.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 100);
}

// ============================================
// LOCAL STORAGE MANAGEMENT
// ============================================

function savePredictionLocally(text, prediction, confidence) {
    try {
        let predictions = JSON.parse(localStorage.getItem(PREDICTION_STORAGE_KEY)) || [];

        // Keep last 50 predictions
        if (predictions.length >= 50) {
            predictions = predictions.slice(-49);
        }

        predictions.push({
            text: text,
            prediction: prediction,
            confidence: confidence,
            timestamp: new Date().toISOString()
        });

        localStorage.setItem(PREDICTION_STORAGE_KEY, JSON.stringify(predictions));
        console.log('Prediction saved locally');
    } catch (error) {
        console.error('Error saving prediction locally:', error);
    }
}

function loadLocalPredictions() {
    try {
        const predictions = JSON.parse(localStorage.getItem(PREDICTION_STORAGE_KEY)) || [];
        return predictions;
    } catch (error) {
        console.error('Error loading local predictions:', error);
        return [];
    }
}

// ============================================
// HISTORY MANAGEMENT
// ============================================

async function loadPredictionHistory() {
    const historyLoading = document.getElementById('historyLoading');
    const historyContent = document.getElementById('historyContent');
    const historyEmpty = document.getElementById('historyEmpty');
    const historyError = document.getElementById('historyError');
    const historyList = document.getElementById('historyList');

    // Reset states
    historyLoading.classList.remove('hidden');
    historyContent.classList.add('hidden');
    historyEmpty.classList.add('hidden');
    historyError.classList.add('hidden');

    try {
        const response = await fetch(`${API_BASE_URL}/predictions-history?limit=20`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json'
            }
        });

        const data = await response.json();

        if (response.ok && data.status === 'success') {
            const predictions = data.predictions;

            if (predictions && predictions.length > 0) {
                // Display predictions
                historyList.innerHTML = predictions.map(pred => createHistoryItemHTML(pred)).join('');
                historyContent.classList.remove('hidden');
            } else {
                historyEmpty.classList.remove('hidden');
            }
        } else {
            // If DB fails, show local predictions
            const localPredictions = loadLocalPredictions();
            if (localPredictions.length > 0) {
                historyList.innerHTML = localPredictions.reverse().map(pred => createHistoryItemHTML(pred)).join('');
                historyContent.classList.remove('hidden');
            } else {
                historyEmpty.classList.remove('hidden');
            }
        }
    } catch (error) {
        console.error('Error loading history:', error);
        
        // Fall back to local predictions
        const localPredictions = loadLocalPredictions();
        if (localPredictions.length > 0) {
            historyList.innerHTML = localPredictions.reverse().map(pred => createHistoryItemHTML(pred)).join('');
            historyContent.classList.remove('hidden');
        } else {
            historyError.classList.remove('hidden');
            historyError.textContent = 'Could not load prediction history. Please ensure the API is running.';
            historyEmpty.classList.add('hidden');
        }
    } finally {
        historyLoading.classList.add('hidden');
    }
}

function createHistoryItemHTML(prediction) {
    const date = new Date(prediction.timestamp);
    const formattedDate = date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
    const confidencePercent = Math.round(prediction.confidence * 100);
    const textPreview = prediction.text.substring(0, 150) + (prediction.text.length > 150 ? '...' : '');
    const badgeClass = prediction.prediction.toLowerCase() === 'fake' ? 'fake' : 'real';

    return `
        <div class="history-item">
            <div class="history-item-text">
                <div class="history-item-input">"${escapeHtml(textPreview)}"</div>
                <div class="history-item-meta">
                    <span><strong>Date:</strong> ${formattedDate}</span>
                    <span class="history-item-badge ${badgeClass}">
                        ${prediction.prediction} (${confidencePercent}%)
                    </span>
                </div>
            </div>
        </div>
    `;
}

function clearHistory() {
    if (confirm('Are you sure you want to clear local prediction history?')) {
        localStorage.removeItem(PREDICTION_STORAGE_KEY);
        document.getElementById('historyEmpty').classList.remove('hidden');
        document.getElementById('historyContent').classList.add('hidden');
        console.log('Local history cleared');
    }
}

// ============================================
// FORM MANAGEMENT
// ============================================

function clearInput() {
    const newsInput = document.getElementById('newsInput');
    newsInput.value = '';
    updateCharCount();
}

function resetResults() {
    document.getElementById('resultCard').classList.add('hidden');
    clearInput();
}

// ============================================
// ERROR HANDLING
// ============================================

function showError(message) {
    const errorMessage = document.getElementById('errorMessage');
    errorMessage.textContent = message;
    errorMessage.classList.remove('hidden');

    // Auto-hide after 5 seconds
    setTimeout(() => {
        errorMessage.classList.add('hidden');
    }, 5000);
}

function clearError() {
    const errorMessage = document.getElementById('errorMessage');
    errorMessage.classList.add('hidden');
}

function showLoading(show) {
    const loadingSpinner = document.getElementById('loadingSpinner');
    const predictBtn = document.getElementById('predictBtn');

    if (show) {
        loadingSpinner.classList.remove('hidden');
        predictBtn.disabled = true;
        predictBtn.textContent = 'Analyzing...';
    } else {
        loadingSpinner.classList.add('hidden');
        predictBtn.disabled = false;
        predictBtn.textContent = 'Analyze Now';
    }
}

// ============================================
// UTILITY FUNCTIONS
// ============================================

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ============================================
// KEYBOARD SHORTCUTS
// ============================================

document.addEventListener('keydown', function(event) {
    // Ctrl/Cmd + Enter to submit
    if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') {
        const activeElement = document.activeElement;
        if (activeElement && activeElement.id === 'newsInput') {
            predictNews();
        }
    }

    // Escape to close result
    if (event.key === 'Escape') {
        const resultCard = document.getElementById('resultCard');
        if (!resultCard.classList.contains('hidden')) {
            resetResults();
        }
    }
});

// ============================================
// CONSOLE LOG
// ============================================

console.log('%c🔍 Fake News Detector Application', 'font-size: 16px; font-weight: bold; color: #2563eb;');
console.log('%cAPI URL: ' + API_BASE_URL, 'color: #10b981;');
console.log('%cApplication is ready!', 'color: #10b981;');
