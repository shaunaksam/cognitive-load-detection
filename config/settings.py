"""
Configuration settings for Cognitive Load Detection System
"""

import os
from pathlib import Path

# Project Root
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / 'data'
MODEL_DIR = DATA_DIR / 'models'
RAW_DATA_DIR = DATA_DIR / 'raw'
PROCESSED_DATA_DIR = DATA_DIR / 'processed'
LOG_DIR = PROJECT_ROOT / 'logs'

# Create directories if they don't exist
for dir_path in [DATA_DIR, MODEL_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, LOG_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# Data Collection Settings
DATA_COLLECTION = {
    'port': 5000,
    'host': '0.0.0.0',
    'debug': True,
    'min_session_duration': 30,  # seconds
    'max_session_duration': 600,  # seconds
}

# Cognitive States
COGNITIVE_STATES = ['focused', 'stressed', 'fatigued']

# Feature Extraction Settings
FEATURE_CONFIG = {
    'window_size': 30,  # Number of keystrokes to analyze
    'sliding_step': 10,  # Sliding window step size
    'min_keystrokes': 20,  # Minimum keystrokes for feature extraction
}

# Typing Tasks for Data Collection
TYPING_TASKS = {
    'focused': [
        "The quick brown fox jumps over the lazy dog near the riverbank.",
        "Machine learning enables computers to learn from data without explicit programming.",
        "Artificial intelligence transforms how we interact with technology every day.",
    ],
    'stressed': [
        "Type as fast as you can: Innovation drives progress in modern society.",
        "Quick typing test: Technology connects people across the globe instantly.",
        "Speed challenge: Data science reveals patterns hidden in information.",
    ],
    'fatigued': [
        "Continue typing this long passage about the importance of rest and recovery in maintaining productivity and mental health over extended periods of work.",
        "Type this extended text discussing how prolonged computer use affects concentration and the value of regular breaks.",
        "Complete this lengthy paragraph about sustainable work practices and managing cognitive resources effectively.",
    ]
}

# Model Training Settings
MODEL_CONFIG = {
    'test_size': 0.2,
    'random_state': 42,
    'cv_folds': 5,
    'n_estimators': 100,  # Random Forest trees
    'max_depth': 10,
    'min_samples_split': 5,
}

# Real-time Detection Settings
REALTIME_CONFIG = {
    'port': 5001,
    'host': '0.0.0.0',
    'debug': True,
    'update_interval': 2.0,  # seconds
    'buffer_size': 100,  # keystrokes to keep in buffer
    'prediction_threshold': 0.6,  # Confidence threshold
}

# Feedback Messages
FEEDBACK_MESSAGES = {
    'focused': [
        "You're in the zone! Keep up the great work.",
        "Excellent focus detected. You're performing well.",
        "Great concentration! You're working efficiently.",
    ],
    'stressed': [
        "High stress detected. Consider taking a short break.",
        "You seem rushed. Take a deep breath and slow down.",
        "Elevated stress levels. A 5-minute break might help.",
    ],
    'fatigued': [
        "Fatigue detected. Time for a break!",
        "You seem tired. Consider resting for 10-15 minutes.",
        "Mental fatigue noticed. A break will improve your productivity.",
    ]
}

HARDWARE_NORMALIZATION = {
    'enabled': True,
    'keyboard_types': {
        'mechanical': {
            'dwell_time_factor': 1.2,  # Longer key press
            'flight_time_factor': 0.95  # Faster release
        },
        'membrane': {
            'dwell_time_factor': 1.0,
            'flight_time_factor': 1.0
        },
        'laptop': {
            'dwell_time_factor': 0.85,
            'flight_time_factor': 1.05
        }
    }
}

# Logging Configuration
LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        },
    },
    'handlers': {
        'file': {
            'class': 'logging.FileHandler',
            'filename': str(LOG_DIR / 'app.log'),
            'formatter': 'standard',
            'level': 'INFO',
        },
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'standard',
            'level': 'DEBUG',
        },
    },
    'root': {
        'handlers': ['file', 'console'],
        'level': 'INFO',
    },
}

# Model File Paths
MODEL_PATH = MODEL_DIR / 'random_forest_model.pkl'
SCALER_PATH = MODEL_DIR / 'feature_scaler.pkl'
FEATURE_NAMES_PATH = MODEL_DIR / 'feature_names.pkl'

# Dataset Settings
DATASET_CONFIG = {
    'min_samples_per_class': 50,
    'feature_columns': [
        'typing_speed', 'avg_pause_duration', 'pause_variance',
        'backspace_rate', 'error_rate', 'burst_typing_ratio',
        'long_pause_ratio', 'typing_rhythm_variance'
    ]
}
