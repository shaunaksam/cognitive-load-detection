"""
Cognitive State Predictor
Utility class for making predictions on new data
"""

import numpy as np
import joblib
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config.settings import MODEL_PATH, SCALER_PATH, FEATURE_NAMES_PATH
import logging

logger = logging.getLogger(__name__)


class CognitiveStatePredictor:
    """Predictor for cognitive state from typing features"""
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_names = None
        
    def load_model(self, model_path=MODEL_PATH, scaler_path=SCALER_PATH,
                   feature_names_path=FEATURE_NAMES_PATH):
        """Load trained model and preprocessing objects"""
        
        try:
            self.model = joblib.load(model_path)
            self.scaler = joblib.load(scaler_path)
            self.feature_names = joblib.load(feature_names_path)
            
            logger.info("Model loaded successfully")
            logger.info(f"Expected features: {self.feature_names}")
            
            return True
            
        except FileNotFoundError as e:
            logger.error(f"Model file not found: {e}")
            logger.error("Please train the model first using train_model.py")
            return False
        
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False
    
    def predict(self, features_dict):
        """
        Predict cognitive state from features
        
        Args:
            features_dict: Dictionary of feature name -> value
            
        Returns:
            dict with 'state', 'confidence', and 'probabilities'
        """
        
        if self.model is None:
            raise ValueError("Model not loaded. Call load_model() first.")
        
        # ✅ FIX: Handle missing or extra features safely
        feature_vector = []
        
        for fname in self.feature_names:
            if fname in features_dict:
                feature_vector.append(features_dict[fname])
            else:
                logger.warning(f"Missing feature: {fname}, using 0.0")
                feature_vector.append(0.0)
        
        feature_vector = np.array(feature_vector).reshape(1, -1)
        
        # Scale features
        feature_vector_scaled = self.scaler.transform(feature_vector)
        
        # Predict
        prediction = self.model.predict(feature_vector_scaled)[0]
        probabilities = self.model.predict_proba(feature_vector_scaled)[0]
        confidence = float(max(probabilities)) 
        
        # Get probabilities for all classes
        class_probabilities = {
            class_name: float(prob)
            for class_name, prob in zip(self.model.classes_, probabilities)
        }
        
        return {
            'state': prediction,
            'confidence': confidence,
            'probabilities': class_probabilities
        }
    
    def predict_batch(self, features_list):
        """
        Predict cognitive states for multiple feature dictionaries
        """
        
        if self.model is None:
            raise ValueError("Model not loaded. Call load_model() first.")
        
        results = []
        
        for features_dict in features_list:
            try:
                result = self.predict(features_dict)
                results.append(result)
            except Exception as e:
                logger.error(f"Error predicting for features: {e}")
                results.append(None)
        
        return results
    
    def get_required_features(self):
        """Get list of required feature names"""
        return self.feature_names if self.feature_names else []


# Example usage
if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    
    predictor = CognitiveStatePredictor()
    
    if predictor.load_model():
        
        example_features = {
            'typing_speed': 4.5,
            'avg_pause_duration': 200.0,
            'pause_variance': 5000.0,
            'backspace_rate': 0.05,
            'error_rate': 0.02,
            'burst_typing_ratio': 0.3,
            'long_pause_ratio': 0.1,
            'typing_rhythm_variance': 80.0,
        }
        
        result = predictor.predict(example_features)
        
        print("\n" + "="*60)
        print("PREDICTION RESULT")
        print("="*60)
        print(f"\nCognitive State: {result['state'].upper()}")
        print(f"Confidence: {result['confidence']*100:.1f}%")
        print("\nProbabilities:")
        for state, prob in result['probabilities'].items():
            print(f"  {state}: {prob*100:.1f}%")
        print("="*60)
    
    else:
        print("\nError: Could not load model.")
        print("Train the model first using:")
        print("  python src/models/train_model.py") 