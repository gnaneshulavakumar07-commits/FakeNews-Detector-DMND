"""
Model Training and Evaluation Module

This module handles:
- Loading and preparing data from CSV/MongoDB
- Text preprocessing
- Model training (Logistic Regression and Multinomial Naive Bayes)
- Model evaluation and comparison
- Saving trained models and vectorizer
"""

import logging
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from database import MongoDatabase
from utils import preprocess_text, create_tfidf_vectorizer, evaluate_model, print_evaluation_results

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class NewsClassifier:
    """
    Fake News Classification model training and evaluation class
    """

    def __init__(self, fake_csv_path, true_csv_path, db_connection_string="mongodb+srv://gnaneshu:gnaneshu12345@cluster0.bvm5cu5.mongodb.net/"):
        """
        Initialize the classifier

        Args:
            fake_csv_path (str): Path to Fake.csv file
            true_csv_path (str): Path to True.csv file
            db_connection_string (str): MongoDB connection string (defaults to MongoDB Atlas)
        """
        self.fake_csv = fake_csv_path
        self.true_csv = true_csv_path
        self.db = MongoDatabase(db_connection_string)
        self.data = None
        self.vectorizer = None
        self.models = {}
        self.best_model = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None

    def load_data(self):
        """
        Load and combine data from CSV files

        Returns:
            pd.DataFrame: Combined dataset with labels
        """
        try:
            logger.info("Loading Fake.csv and True.csv...")

            # Load datasets
            fake_df = pd.read_csv(self.fake_csv)
            true_df = pd.read_csv(self.true_csv)

            logger.info(f"Fake news articles: {len(fake_df)}")
            logger.info(f"True news articles: {len(true_df)}")

            # Add labels
            fake_df['label'] = 0
            true_df['label'] = 1

            # Combine datasets
            df = pd.concat([fake_df, true_df], ignore_index=True)
            logger.info(f"Combined dataset size: {len(df)}")

            # Remove null values
            initial_size = len(df)
            df = df.dropna(subset=['title', 'text'])
            removed_rows = initial_size - len(df)
            logger.info(f"Removed {removed_rows} rows with null values")

            # Create 'content' column by combining title and text
            df['content'] = df['title'].fillna('') + ' ' + df['text'].fillna('')

            # Keep only required columns
            df = df[['content', 'label']]

            self.data = df
            logger.info(f"Data preparation complete. Final dataset size: {len(df)}")

            return df
        except FileNotFoundError as e:
            logger.error(f"CSV file not found: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            raise

    def insert_data_to_mongodb(self):
        """
        Insert combined data into MongoDB
        """
        try:
            if self.data is None:
                logger.error("Data not loaded. Call load_data() first.")
                return

            logger.info("Inserting data into MongoDB...")
            data_dict = self.data.to_dict('records')
            self.db.insert_news_data(data_dict)
            logger.info("Data successfully inserted into MongoDB")
        except Exception as e:
            logger.error(f"Error inserting data to MongoDB: {str(e)}")
            raise

    def preprocess_data(self):
        """
        Preprocess text data
        """
        try:
            if self.data is None:
                logger.error("Data not loaded. Call load_data() first.")
                return

            logger.info("Preprocessing text data...")
            self.data['content'] = self.data['content'].apply(preprocess_text)
            logger.info("Text preprocessing complete")
        except Exception as e:
            logger.error(f"Error preprocessing data: {str(e)}")
            raise

    def vectorize_text(self):
        """
        Convert text to TF-IDF vectors
        """
        try:
            if self.data is None:
                logger.error("Data not loaded. Call load_data() first.")
                return

            logger.info("Creating TF-IDF vectors...")
            self.vectorizer = create_tfidf_vectorizer(max_features=5000, ngram_range=(1, 2))
            X = self.vectorizer.fit_transform(self.data['content'])
            y = self.data['label'].values

            logger.info(f"TF-IDF vectorization complete. Shape: {X.shape}")
            return X, y
        except Exception as e:
            logger.error(f"Error vectorizing text: {str(e)}")
            raise

    def split_data(self, X, y, test_size=0.2, random_state=42):
        """
        Split data into training and testing sets

        Args:
            X: Feature vectors
            y: Labels
            test_size (float): Proportion of test set
            random_state (int): Random seed for reproducibility

        Returns:
            tuple: (X_train, X_test, y_train, y_test)
        """
        try:
            logger.info(f"Splitting data with test_size={test_size}...")
            self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
                X, y, test_size=test_size, random_state=random_state
            )
            logger.info(f"Training set size: {len(self.y_train)}")
            logger.info(f"Testing set size: {len(self.y_test)}")
            return self.X_train, self.X_test, self.y_train, self.y_test
        except Exception as e:
            logger.error(f"Error splitting data: {str(e)}")
            raise

    def train_logistic_regression(self):
        """
        Train Logistic Regression model

        Returns:
            model: Trained LogisticRegression model
        """
        try:
            logger.info("Training Logistic Regression model...")
            model = LogisticRegression(
                max_iter=1000,
                random_state=42,
                n_jobs=-1,
                solver='lbfgs'
            )
            model.fit(self.X_train, self.y_train)
            logger.info("Logistic Regression training complete")
            return model
        except Exception as e:
            logger.error(f"Error training Logistic Regression: {str(e)}")
            raise

    def train_multinomial_nb(self):
        """
        Train Multinomial Naive Bayes model

        Returns:
            model: Trained MultinomialNB model
        """
        try:
            logger.info("Training Multinomial Naive Bayes model...")
            model = MultinomialNB(alpha=1.0)
            model.fit(self.X_train, self.y_train)
            logger.info("Multinomial Naive Bayes training complete")
            return model
        except Exception as e:
            logger.error(f"Error training Multinomial Naive Bayes: {str(e)}")
            raise

    def train_all_models(self):
        """
        Train all models and evaluate them
        """
        try:
            logger.info("Starting model training process...")

            # Train Logistic Regression
            lr_model = self.train_logistic_regression()
            y_pred_lr = lr_model.predict(self.X_test)
            lr_metrics = evaluate_model(self.y_test, y_pred_lr, "Logistic Regression")
            self.models['Logistic Regression'] = {
                'model': lr_model,
                'metrics': lr_metrics,
                'accuracy': lr_metrics['accuracy']
            }
            print_evaluation_results(lr_metrics, "Logistic Regression")

            # Train Multinomial Naive Bayes
            nb_model = self.train_multinomial_nb()
            y_pred_nb = nb_model.predict(self.X_test)
            nb_metrics = evaluate_model(self.y_test, y_pred_nb, "Multinomial Naive Bayes")
            self.models['Multinomial Naive Bayes'] = {
                'model': nb_model,
                'metrics': nb_metrics,
                'accuracy': nb_metrics['accuracy']
            }
            print_evaluation_results(nb_metrics, "Multinomial Naive Bayes")

            # Find best model
            self.select_best_model()

        except Exception as e:
            logger.error(f"Error in training process: {str(e)}")
            raise

    def select_best_model(self):
        """
        Select the model with best accuracy
        """
        try:
            best_model_name = max(
                self.models.keys(),
                key=lambda x: self.models[x]['accuracy']
            )
            self.best_model = self.models[best_model_name]

            print(f"\n{'='*50}")
            print(f"BEST MODEL: {best_model_name}")
            print(f"Accuracy: {self.best_model['accuracy']:.4f}")
            print(f"{'='*50}\n")

            logger.info(f"Best model selected: {best_model_name} with accuracy: {self.best_model['accuracy']:.4f}")
        except Exception as e:
            logger.error(f"Error selecting best model: {str(e)}")
            raise

    def save_models(self, model_path="model.pkl", vectorizer_path="vectorizer.pkl"):
        """
        Save best model and vectorizer using joblib

        Args:
            model_path (str): Path to save model
            vectorizer_path (str): Path to save vectorizer
        """
        try:
            if self.best_model is None:
                logger.error("No model to save. Train models first.")
                return

            logger.info(f"Saving best model to {model_path}...")
            joblib.dump(self.best_model['model'], model_path)
            logger.info(f"Best model saved successfully")

            logger.info(f"Saving vectorizer to {vectorizer_path}...")
            joblib.dump(self.vectorizer, vectorizer_path)
            logger.info(f"Vectorizer saved successfully")

        except Exception as e:
            logger.error(f"Error saving models: {str(e)}")
            raise

    def run_complete_pipeline(self):
        """
        Run complete pipeline: load -> preprocess -> train -> save
        """
        try:
            logger.info("Starting complete training pipeline...")

            # Load data
            self.load_data()

            # Insert to MongoDB
            self.insert_data_to_mongodb()

            # Preprocess
            self.preprocess_data()

            # Vectorize
            X, y = self.vectorize_text()

            # Split
            self.split_data(X, y)

            # Train and evaluate
            self.train_all_models()

            # Save models
            self.save_models()

            logger.info("Pipeline completed successfully!")

        except Exception as e:
            logger.error(f"Error in pipeline: {str(e)}")
            raise
        finally:
            self.db.close_connection()


if __name__ == "__main__":
    # Run training pipeline
    try:
        classifier = NewsClassifier(
            fake_csv_path="Fake.csv",
            true_csv_path="True.csv"
        )
        classifier.run_complete_pipeline()
    except Exception as e:
        logger.error(f"Training failed: {str(e)}")
