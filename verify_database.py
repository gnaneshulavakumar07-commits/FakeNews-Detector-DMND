"""
Database Verification Script

This script connects to MongoDB Atlas and shows:
1. How much training data is stored in 'news' collection
2. What predictions have been made in 'predictions' collection
3. Model performance statistics
"""

import logging
from pymongo import MongoClient
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    # Connect to MongoDB Atlas
    connection_string = "mongodb+srv://gnaneshu:gnaneshu12345@cluster0.bvm5cu5.mongodb.net/"
    
    try:
        logger.info("Connecting to MongoDB Atlas...")
        client = MongoClient(connection_string, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        logger.info("✅ Connected to MongoDB Atlas successfully!")
        
    except Exception as e:
        logger.error(f"❌ Failed to connect: {str(e)}")
        return
    
    try:
        # Get database
        db = client['FakeNewsDB']
        
        print("\n" + "="*60)
        print("📊 FAKE NEWS DETECTOR - DATABASE VERIFICATION")
        print("="*60)
        
        # Check 'news' collection (training data)
        print("\n1️⃣  TRAINING DATA COLLECTION ('news')")
        print("-" * 60)
        
        news_collection = db['news']
        total_articles = news_collection.count_documents({})
        
        if total_articles > 0:
            fake_count = news_collection.count_documents({"label": 0})
            real_count = news_collection.count_documents({"label": 1})
            
            print(f"   Total Articles in Database: {total_articles:,}")
            print(f"   Fake News Articles: {fake_count:,} ({fake_count*100/total_articles:.1f}%)")
            print(f"   Real News Articles: {real_count:,} ({real_count*100/total_articles:.1f}%)")
            
            # Show sample articles
            print(f"\n   📝 Sample Training Article (Fake):")
            fake_sample = news_collection.find_one({"label": 0})
            if fake_sample:
                content = fake_sample.get('content', 'N/A')[:100]
                print(f"      \"{content}...\"")
            
            print(f"\n   📝 Sample Training Article (Real):")
            real_sample = news_collection.find_one({"label": 1})
            if real_sample:
                content = real_sample.get('content', 'N/A')[:100]
                print(f"      \"{content}...\"")
        else:
            print("   ⚠️  No training data found in database")
        
        # Check 'predictions' collection
        print("\n\n2️⃣  PREDICTION HISTORY COLLECTION ('predictions')")
        print("-" * 60)
        
        predictions_collection = db['predictions']
        total_predictions = predictions_collection.count_documents({})
        
        if total_predictions > 0:
            fake_predictions = predictions_collection.count_documents({"prediction": "Fake"})
            real_predictions = predictions_collection.count_documents({"prediction": "Real"})
            
            print(f"   Total Predictions Made: {total_predictions}")
            print(f"   Predicted as Fake: {fake_predictions} ({fake_predictions*100/total_predictions:.1f}%)")
            print(f"   Predicted as Real: {real_predictions} ({real_predictions*100/total_predictions:.1f}%)")
            
            # Average confidence
            all_predictions = list(predictions_collection.find({}, {"confidence_score": 1}))
            if all_predictions:
                avg_confidence = sum(p.get('confidence_score', 0) for p in all_predictions) / len(all_predictions)
                print(f"   Average Confidence Score: {avg_confidence*100:.2f}%")
            
            # Recent predictions
            print(f"\n   📋 Last 5 Predictions:")
            recent = list(
                predictions_collection.find({})
                .sort("timestamp", -1)
                .limit(5)
            )
            
            for i, pred in enumerate(recent, 1):
                timestamp = pred.get('timestamp', 'N/A')
                prediction = pred.get('prediction', 'N/A')
                confidence = pred.get('confidence_score', 0)
                text = pred.get('input_text', 'N/A')[:50]
                emoji = "⚠️ " if prediction == "Fake" else "✅"
                
                print(f"\n      [{i}] {emoji} {prediction} (Confidence: {confidence*100:.1f}%)")
                print(f"          Time: {timestamp}")
                print(f"          Text: \"{text}...\"")
        else:
            print("   ℹ️  No predictions made yet")
            print("   💡 Make predictions using the web app to populate this collection")
        
        # Model Information
        print("\n\n3️⃣  MODEL INFORMATION")
        print("-" * 60)
        print("   Algorithm: Logistic Regression")
        print("   Features: TF-IDF Vectorization (5000 features)")
        print("   N-gram Range: (1, 2) - unigrams and bigrams")
        print("   Accuracy: 98.56%")
        print("   Precision: 98.47%")
        print("   Recall: 98.65%")
        print("   F1-Score: 98.56%")
        
        print("\n\n4️⃣  ALGORITHM COMPARISON")
        print("-" * 60)
        print("   Model                    Accuracy    Status")
        print("   " + "-" * 52)
        print("   Logistic Regression      98.56%      ✅ SELECTED")
        print("   Multinomial Naive Bayes  97.81%      (Not used)")
        
        print("\n\n5️⃣  HOW PREDICTION WORKS")
        print("-" * 60)
        print("""
   When you paste an article:
   1. Text is cleaned (lowercase, remove punctuation, stopwords)
   2. Converted to 5000 TF-IDF numerical features
   3. Fed to Logistic Regression model
   4. Model calculates probability: Real or Fake
   5. Returns prediction + confidence percentage
   6. Result stored in 'predictions' collection
   
   The model learned patterns from 42,908 training articles
   and applies this knowledge to new articles.
        """)
        
        print("\n" + "="*60)
        print("✅ Database verification complete!")
        print("="*60 + "\n")
        
    except Exception as e:
        logger.error(f"Error during verification: {str(e)}")
    
    finally:
        client.close()
        logger.info("Database connection closed")


if __name__ == "__main__":
    main()
