"""
Text Preprocessing and Utility Functions Module

This module provides functions for:
- Text cleaning and preprocessing
- NLTK setup and stopword management
- TF-IDF vectorization
- Model evaluation metrics
"""

import logging
import re
import string
import nltk
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Download required NLTK data
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    logger.info("Downloading NLTK stopwords...")
    nltk.download('stopwords', quiet=True)


def preprocess_text(text):
    """
    Clean and preprocess text data

    Steps:
    1. Convert to lowercase
    2. Remove URLs
    3. Remove email addresses
    4. Remove punctuation and special characters
    5. Remove extra whitespace
    6. Remove stopwords

    Args:
        text (str): Raw text to preprocess

    Returns:
        str: Cleaned and preprocessed text
    """
    try:
        # Handle None or non-string values
        if not isinstance(text, str):
            return ""

        # Convert to lowercase
        text = text.lower()

        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)

        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)

        # Remove punctuation and special characters
        text = re.sub(f'[{re.escape(string.punctuation)}]', '', text)

        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()

        # Remove stopwords
        stop_words = set(stopwords.words('english'))
        words = text.split()
        words = [word for word in words if word not in stop_words and len(word) > 2]
        text = ' '.join(words)

        return text
    except Exception as e:
        logger.error(f"Error preprocessing text: {str(e)}")
        return ""


def create_tfidf_vectorizer(max_features=5000, ngram_range=(1, 2)):
    """
    Create TF-IDF vectorizer with specified parameters

    Args:
        max_features (int): Maximum number of features
        ngram_range (tuple): N-gram range (min_n, max_n)

    Returns:
        TfidfVectorizer: Configured vectorizer object
    """
    try:
        vectorizer = TfidfVectorizer(
            max_features=max_features,
            ngram_range=ngram_range,
            min_df=2,
            max_df=0.8,
            sublinear_tf=True
        )
        logger.info(
            f"TF-IDF vectorizer created with max_features={max_features}, ngram_range={ngram_range}"
        )
        return vectorizer
    except Exception as e:
        logger.error(f"Error creating vectorizer: {str(e)}")
        raise


def evaluate_model(y_true, y_pred, model_name="Model"):
    """
    Evaluate model performance with multiple metrics

    Args:
        y_true (array): True labels
        y_pred (array): Predicted labels
        model_name (str): Name of the model for logging

    Returns:
        dict: Dictionary containing evaluation metrics
    """
    try:
        accuracy = accuracy_score(y_true, y_pred)
        precision = precision_score(y_true, y_pred, average='weighted', zero_division=0)
        recall = recall_score(y_true, y_pred, average='weighted', zero_division=0)
        f1 = f1_score(y_true, y_pred, average='weighted', zero_division=0)
        cm = confusion_matrix(y_true, y_pred)

        metrics = {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'confusion_matrix': cm
        }

        # Log results
        logger.info(f"\n{model_name} Performance Metrics:")
        logger.info(f"  Accuracy:  {accuracy:.4f}")
        logger.info(f"  Precision: {precision:.4f}")
        logger.info(f"  Recall:    {recall:.4f}")
        logger.info(f"  F1-Score:  {f1:.4f}")
        logger.info(f"  Confusion Matrix:\n{cm}")

        return metrics
    except Exception as e:
        logger.error(f"Error evaluating model: {str(e)}")
        raise


def print_evaluation_results(metrics, model_name="Model"):
    """
    Pretty print evaluation results

    Args:
        metrics (dict): Dictionary of evaluation metrics
        model_name (str): Name of the model
    """
    print(f"\n{'='*50}")
    print(f"{model_name} - Evaluation Results")
    print(f"{'='*50}")
    print(f"Accuracy:  {metrics['accuracy']:.4f}")
    print(f"Precision: {metrics['precision']:.4f}")
    print(f"Recall:    {metrics['recall']:.4f}")
    print(f"F1-Score:  {metrics['f1_score']:.4f}")
    print(f"\nConfusion Matrix:")
    print(metrics['confusion_matrix'])
    print(f"{'='*50}\n")
