"""
MongoDB Database Operations Module

This module handles all MongoDB operations including:
- Connection management
- Database and collection creation
- Data insertion and retrieval
- Prediction storage
"""

import logging
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError, DuplicateKeyError
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class MongoDatabase:
    """
    MongoDB database management class for handling all database operations
    """

    def __init__(self, connection_string="mongodb+srv://gnaneshu:gnaneshu12345@cluster0.bvm5cu5.mongodb.net/"):
        """
        Initialize MongoDB connection

        Args:
            connection_string (str): MongoDB connection URL (defaults to MongoDB Atlas)
        """
        self.connection_string = connection_string
        self.client = None
        self.db = None
        self.connect()

    def connect(self):
        """
        Establish connection to MongoDB
        """
        try:
            self.client = MongoClient(self.connection_string, serverSelectionTimeoutMS=5000)
            # Verify connection
            self.client.admin.command('ping')
            self.db = self.client['FakeNewsDB']
            logger.info("Successfully connected to MongoDB")
        except ServerSelectionTimeoutError:
            logger.error(
                "Failed to connect to MongoDB. Make sure MongoDB is running on localhost:27017"
            )
            raise

    def insert_news_data(self, data):
        """
        Insert news data into MongoDB collection

        Args:
            data (list): List of news document dictionaries

        Returns:
            result: Insertion result with inserted IDs
        """
        try:
            collection = self.db['news']
            # Clear existing data if collection exists
            collection.delete_many({})
            logger.info(f"Inserting {len(data)} documents into 'news' collection")
            result = collection.insert_many(data)
            logger.info(f"Successfully inserted {len(result.inserted_ids)} documents")
            return result
        except Exception as e:
            logger.error(f"Error inserting data: {str(e)}")
            raise

    def fetch_news_data(self):
        """
        Fetch all news data from MongoDB

        Returns:
            list: List of news documents
        """
        try:
            collection = self.db['news']
            data = list(collection.find({}, {'_id': 0}))
            logger.info(f"Retrieved {len(data)} documents from 'news' collection")
            return data
        except Exception as e:
            logger.error(f"Error fetching data: {str(e)}")
            raise

    def store_prediction(self, input_text, prediction, confidence_score):
        """
        Store prediction result in MongoDB

        Args:
            input_text (str): Input news text
            prediction (str): Prediction result ("Fake" or "Real")
            confidence_score (float): Confidence score of prediction
        """
        try:
            collection = self.db['predictions']
            prediction_doc = {
                "input_text": input_text,
                "prediction": prediction,
                "confidence_score": confidence_score,
                "timestamp": datetime.now()
            }
            result = collection.insert_one(prediction_doc)
            logger.info(f"Prediction stored with ID: {result.inserted_id}")
            return result
        except Exception as e:
            logger.error(f"Error storing prediction: {str(e)}")
            raise

    def get_predictions_history(self, limit=10):
        """
        Retrieve prediction history from MongoDB

        Args:
            limit (int): Number of recent predictions to retrieve

        Returns:
            list: List of prediction documents
        """
        try:
            collection = self.db['predictions']
            predictions = list(
                collection.find({}, {'_id': 0})
                .sort("timestamp", -1)
                .limit(limit)
            )
            logger.info(f"Retrieved {len(predictions)} predictions")
            return predictions
        except Exception as e:
            logger.error(f"Error retrieving predictions: {str(e)}")
            raise

    def close_connection(self):
        """
        Close MongoDB connection
        """
        try:
            if self.client:
                self.client.close()
                logger.info("MongoDB connection closed")
        except Exception as e:
            logger.error(f"Error closing connection: {str(e)}")

    def __del__(self):
        """
        Destructor to ensure connection is closed
        """
        self.close_connection()
