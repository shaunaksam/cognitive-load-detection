"""
Model Training Module
Train Random Forest classifier for cognitive state prediction
"""

import pandas as pd
import numpy as np
from pathlib import Path
import joblib
import sys
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import matplotlib.pyplot as plt
import seaborn as sns

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config.settings import (
    MODEL_CONFIG, PROCESSED_DATA_DIR, MODEL_DIR,
    MODEL_PATH, SCALER_PATH, FEATURE_NAMES_PATH,
    DATASET_CONFIG, COGNITIVE_STATES
)
import logging

logger = logging.getLogger(__name__)


class CognitiveLoadModel:
    """Random Forest model for cognitive load detection"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = None
        self.class_names = COGNITIVE_STATES
        
    def prepare_data(self, df: pd.DataFrame):
        """Prepare features and labels"""
        # Use configured feature columns
        feature_cols = DATASET_CONFIG['feature_columns']
        
        # Check if all required features exist
        missing_cols = set(feature_cols) - set(df.columns)
        if missing_cols:
            logger.warning(f"Missing feature columns: {missing_cols}")
            feature_cols = [col for col in feature_cols if col in df.columns]
        
        X = df[feature_cols].values
        y = df['cognitive_state'].values
        
        self.feature_names = feature_cols
        
        logger.info(f"Features shape: {X.shape}")
        logger.info(f"Labels shape: {y.shape}")
        logger.info(f"Class distribution:\n{pd.Series(y).value_counts()}")
        
        return X, y
    
    def train(self, X_train, y_train):
        """Train the Random Forest model"""
        logger.info("Training Random Forest model...")
        
        self.model = RandomForestClassifier(
            n_estimators=MODEL_CONFIG['n_estimators'],
            max_depth=MODEL_CONFIG['max_depth'],
            min_samples_split=MODEL_CONFIG['min_samples_split'],
            random_state=MODEL_CONFIG['random_state'],
            n_jobs=-1,
            class_weight='balanced'  # Handle class imbalance
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        
        # Train model
        self.model.fit(X_train_scaled, y_train)
        
        logger.info("Model training complete")
        
    def evaluate(self, X_test, y_test):
        """Evaluate model performance"""
        logger.info("Evaluating model...")
        
        X_test_scaled = self.scaler.transform(X_test)
        y_pred = self.model.predict(X_test_scaled)
        
        # Accuracy
        accuracy = accuracy_score(y_test, y_pred)
        logger.info(f"Test Accuracy: {accuracy:.4f}")
        
        # Classification report
        report = classification_report(y_test, y_pred, 
                                      target_names=self.class_names)
        logger.info(f"\nClassification Report:\n{report}")
        
        # Confusion matrix
        cm = confusion_matrix(y_test, y_pred, labels=self.class_names)
        
        return {
            'accuracy': accuracy,
            'predictions': y_pred,
            'confusion_matrix': cm,
            'classification_report': report
        }
    
    def cross_validate(self, X, y, cv=5):
        """Perform cross-validation"""
        logger.info(f"Performing {cv}-fold cross-validation...")
        
        X_scaled = self.scaler.fit_transform(X)
        
        scores = cross_val_score(self.model, X_scaled, y, 
                                cv=cv, scoring='accuracy')
        
        logger.info(f"CV Accuracy: {scores.mean():.4f} (+/- {scores.std() * 2:.4f})")
        
        return scores
    
    def get_feature_importance(self):
        """Get feature importance scores"""
        if self.model is None:
            logger.warning("Model not trained yet")
            return None
        
        importance_df = pd.DataFrame({
            'feature': self.feature_names,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        return importance_df
    
    def save(self, model_path=MODEL_PATH, scaler_path=SCALER_PATH, 
             feature_names_path=FEATURE_NAMES_PATH):
        """Save model, scaler, and feature names"""
        logger.info("Saving model...")
        
        joblib.dump(self.model, model_path)
        joblib.dump(self.scaler, scaler_path)
        joblib.dump(self.feature_names, feature_names_path)
        
        logger.info(f"Model saved to {model_path}")
        logger.info(f"Scaler saved to {scaler_path}")
        logger.info(f"Feature names saved to {feature_names_path}")
    
    def load(self, model_path=MODEL_PATH, scaler_path=SCALER_PATH,
             feature_names_path=FEATURE_NAMES_PATH):
        """Load trained model"""
        logger.info("Loading model...")
        
        self.model = joblib.load(model_path)
        self.scaler = joblib.load(scaler_path)
        self.feature_names = joblib.load(feature_names_path)
        
        logger.info("Model loaded successfully")


def plot_confusion_matrix(cm, class_names, save_path=None):
    """Plot confusion matrix"""
    plt.figure(figsize=(10, 8))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=class_names,
                yticklabels=class_names)
    plt.title('Confusion Matrix', fontsize=16)
    plt.ylabel('True Label', fontsize=12)
    plt.xlabel('Predicted Label', fontsize=12)
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        logger.info(f"Confusion matrix saved to {save_path}")
    
    plt.close()


def plot_feature_importance(importance_df, save_path=None):
    """Plot feature importance"""
    plt.figure(figsize=(10, 6))
    sns.barplot(data=importance_df, x='importance', y='feature', 
                palette='viridis')
    plt.title('Feature Importance', fontsize=16)
    plt.xlabel('Importance Score', fontsize=12)
    plt.ylabel('Feature', fontsize=12)
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        logger.info(f"Feature importance plot saved to {save_path}")
    
    plt.close()


def train_and_evaluate_model(data_path=None):
    """Complete training pipeline"""
    
    if data_path is None:
        data_path = PROCESSED_DATA_DIR / 'features_dataset.csv'
    
    # Load data
    logger.info(f"Loading data from {data_path}")
    df = pd.read_csv(data_path)
    
    # Check minimum samples
    min_samples = DATASET_CONFIG['min_samples_per_class']
    class_counts = df['cognitive_state'].value_counts()
    
    if any(class_counts < min_samples):
        logger.warning(f"Some classes have fewer than {min_samples} samples:")
        logger.warning(f"\n{class_counts}")
        logger.warning("Model performance may be limited. Collect more data!")
    
    # Initialize model
    model = CognitiveLoadModel()
    
    # Prepare data
    X, y = model.prepare_data(df)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=MODEL_CONFIG['test_size'],
        random_state=MODEL_CONFIG['random_state'],
        stratify=y
    )
    
    logger.info(f"Training set: {X_train.shape[0]} samples")
    logger.info(f"Test set: {X_test.shape[0]} samples")
    
    # Train model
    model.train(X_train, y_train)
    
    # Evaluate
    results = model.evaluate(X_test, y_test)
    
    # Cross-validation
    cv_scores = model.cross_validate(X, y, cv=MODEL_CONFIG['cv_folds'])
    
    # Feature importance
    importance_df = model.get_feature_importance()
    logger.info(f"\nFeature Importance:\n{importance_df}")
    
    # Save model
    model.save()
    
    # Generate plots
    plot_confusion_matrix(
        results['confusion_matrix'],
        model.class_names,
        MODEL_DIR / 'confusion_matrix.png'
    )
    
    plot_feature_importance(
        importance_df,
        MODEL_DIR / 'feature_importance.png'
    )
    
    return model, results


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger.info("Starting model training pipeline...")
    
    try:
        model, results = train_and_evaluate_model()
        
        print("\n" + "="*60)
        print("MODEL TRAINING COMPLETE!")
        print("="*60)
        print(f"\nTest Accuracy: {results['accuracy']:.4f}")
        print("\nModel and visualizations saved to:", MODEL_DIR)
        print("\nYou can now use the model for real-time detection!")
        print("="*60)
        
    except FileNotFoundError:
        logger.error("\nError: Feature dataset not found!")
        logger.error("Please run feature extraction first:")
        logger.error("  python src/feature_extraction/extract_features.py")
        sys.exit(1)
    
    except Exception as e:
        logger.error(f"Error during training: {str(e)}")
        raise
