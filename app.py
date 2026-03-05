"""
Flask API for Fake News Prediction

This module provides:
- REST API endpoint for predictions
- Integration with trained models
- MongoDB storage for predictions
- Error handling and logging
"""

import logging
import os
import json
import joblib
from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from database import MongoDatabase
from utils import preprocess_text

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)

# Enable CORS for all routes
CORS(app, resources={
    r"/": {"origins": "*"},
    r"/style.css": {"origins": "*"},
    r"/script.js": {"origins": "*"},
    r"/predict": {"origins": "*"},
    r"/health": {"origins": "*"},
    r"/predictions-history": {"origins": "*"}
})

# Global variables for model and vectorizer
model = None
vectorizer = None
db = None


def load_models():
    """
    Load the trained model and vectorizer
    """
    global model, vectorizer

    try:
        # Check if model files exist
        if not os.path.exists("model.pkl"):
            logger.error("model.pkl not found. Please train the model first using train_model.py")
            return False

        if not os.path.exists("vectorizer.pkl"):
            logger.error("vectorizer.pkl not found. Please train the model first using train_model.py")
            return False

        logger.info("Loading trained model and vectorizer...")
        model = joblib.load("model.pkl")
        vectorizer = joblib.load("vectorizer.pkl")
        logger.info("Models loaded successfully")
        return True

    except Exception as e:
        logger.error(f"Error loading models: {str(e)}")
        return False


def initialize_database():
    """
    Initialize MongoDB connection
    """
    global db

    try:
        logger.info("Initializing MongoDB connection...")
        db = MongoDatabase("mongodb+srv://gnaneshu:gnaneshu12345@cluster0.bvm5cu5.mongodb.net/")
        logger.info("Database connection established")
        return True
    except Exception as e:
        logger.error(f"Error initializing database: {str(e)}")
        return False


def predict_news(text):
    """
    Predict if news is fake or real

    Args:
        text (str): News text to predict

    Returns:
        tuple: (prediction, confidence_score)
    """
    try:
        # Preprocess text
        cleaned_text = preprocess_text(text)

        logger.debug(f"Original text: {text[:200]}")
        logger.debug(f"Cleaned text: {cleaned_text}")

        if not cleaned_text:
            logger.warning("Cleaned text is empty after preprocessing")
            return None, 0.0

        # Vectorize text
        X = vectorizer.transform([cleaned_text])
        logger.debug(f"Vectorized shape: {getattr(X, 'shape', None)}")

        # Get prediction
        prediction_label = model.predict(X)[0]

        # Get confidence score (probability)
        if hasattr(model, 'predict_proba'):
            probabilities = model.predict_proba(X)[0]
            confidence_score = max(probabilities)
            logger.debug(f"Probabilities: {probabilities}")
        else:
            confidence_score = 0.5

        # Convert label to string
        prediction = "Real" if int(prediction_label) == 1 else "Fake"

        logger.info(f"Prediction: {prediction} (label={prediction_label}, confidence={confidence_score:.4f})")
        return prediction, float(confidence_score)

    except Exception as e:
        logger.error(f"Error in prediction: {str(e)}")
        return None, 0.0


@app.route('/', methods=['GET'])
def serve_index():
    """
    Serve the index.html file at root endpoint
    """
    try:
        return send_file("index.html")
    except FileNotFoundError:
        return jsonify({
            "status": "error",
            "message": "index.html not found"
        }), 404


@app.route('/style.css', methods=['GET'])
def serve_css():
    """
    Serve the CSS file
    """
    try:
        directory = os.path.dirname(__file__)
        return send_from_directory(directory, 'style.css', mimetype='text/css')
    except FileNotFoundError:
        return jsonify({
            "status": "error",
            "message": "style.css not found"
        }), 404


@app.route('/script.js', methods=['GET'])
def serve_js():
    """
    Serve the JavaScript file
    """
    try:
        directory = os.path.dirname(__file__)
        return send_from_directory(directory, 'script.js', mimetype='application/javascript')
    except FileNotFoundError:
        return jsonify({
            "status": "error",
            "message": "script.js not found"
        }), 404


@app.route('/predict', methods=['POST'])
def predict():
    """
    Flask endpoint for news prediction

    Expected JSON:
    {
        "text": "news content here"
    }

    Returns:
    {
        "prediction": "Fake" or "Real",
        "confidence": 0.92,
        "status": "success"
    }
    """
    try:
        # Validate request
        if not request.is_json:
            return jsonify({
                "status": "error",
                "message": "Request must be JSON"
            }), 400

        data = request.get_json()
        logger.debug(f"Received /predict request data: {str(data)[:500]}")

        # Check if text field exists
        if 'text' not in data or not data['text']:
            return jsonify({
                "status": "error",
                "message": "Missing or empty 'text' field"
            }), 400

        text = data['text']

        # Make prediction
        prediction, confidence = predict_news(text)

        if prediction is None:
            return jsonify({
                "status": "error",
                "message": "Prediction failed. Text may be empty after preprocessing."
            }), 400

        # Store prediction in MongoDB
        try:
            db.store_prediction(text, prediction, confidence)
        except Exception as e:
            logger.warning(f"Could not store prediction in MongoDB: {str(e)}")

        # Return response
        response = {
            "status": "success",
            "prediction": prediction,
            "confidence": round(confidence, 4)
        }

        logger.info(f"Prediction made: {prediction} (confidence: {confidence:.4f})")
        return jsonify(response), 200

    except Exception as e:
        logger.error(f"Error in predict endpoint: {str(e)}")
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@app.route('/health', methods=['GET'])
def health():
    """
    Health check endpoint
    """
    return jsonify({
        "status": "healthy",
        "model_loaded": model is not None,
        "vectorizer_loaded": vectorizer is not None,
        "database_connected": db is not None
    }), 200


@app.route('/predictions-history', methods=['GET'])
def predictions_history():
    """
    Get recent predictions from MongoDB

    Query parameter:
    - limit (int): Number of recent predictions to retrieve (default: 10)
    """
    try:
        limit = request.args.get('limit', default=10, type=int)

        if db is None:
            return jsonify({
                "status": "error",
                "message": "Database not connected"
            }), 500

        history = db.get_predictions_history(limit)

        return jsonify({
            "status": "success",
            "count": len(history),
            "predictions": history
        }), 200

    except Exception as e:
        logger.error(f"Error retrieving predictions history: {str(e)}")
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@app.errorhandler(404)
def not_found(error):
    """
    Handle 404 errors
    """
    return jsonify({
        "status": "error",
        "message": "Endpoint not found"
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """
    Handle 500 errors
    """
    return jsonify({
        "status": "error",
        "message": "Internal server error"
    }), 500


def init_app():
    """
    Initialize the Flask application
    """
    logger.info("Initializing Flask application...")

    # Load models
    if not load_models():
        logger.warning("Models could not be loaded. API will be partially functional.")

    # Initialize database
    if not initialize_database():
        logger.warning("Database could not be initialized. Predictions won't be stored.")

    logger.info("Flask application initialized successfully")


if __name__ == '__main__':
    init_app()
    logger.info("Starting Flask API server on http://localhost:5000")
    app.run(debug=True, host='localhost', port=5000)
