"""
Real-time Cognitive Load Monitoring Application
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import numpy as np
from collections import deque
from datetime import datetime
from pathlib import Path
import sys
import random

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import (
    REALTIME_CONFIG, MODEL_PATH, SCALER_PATH, FEATURE_NAMES_PATH,
    FEEDBACK_MESSAGES, LOGGING_CONFIG
)
import logging.config
import joblib

logging.config.dictConfig(LOGGING_CONFIG)
logger = logging.getLogger(__name__)

app = Flask(__name__,
            template_folder='../../templates',
            static_folder='../../static')
CORS(app)


class RealTimePredictor:
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_names = None
        self.keystroke_buffer = deque(maxlen=REALTIME_CONFIG['buffer_size'])
        self.last_prediction = None
        self.prediction_confidence = 0.0

    def load_model(self):
        try:
            self.model = joblib.load(MODEL_PATH)
            self.scaler = joblib.load(SCALER_PATH)
            self.feature_names = joblib.load(FEATURE_NAMES_PATH)
            logger.info("Model loaded successfully")
            return True
        except FileNotFoundError:
            logger.error("Model files not found. Train model first!")
            return False

    def add_keystroke(self, keystroke_data):
        self.keystroke_buffer.append(keystroke_data)

    def calculate_features(self):
        if len(self.keystroke_buffer) < 20:
            return None

        keystrokes = list(self.keystroke_buffer)

        print("BUFFER SIZE:", len(keystrokes))

        keydown_events = [k for k in keystrokes if k.get('event_type') == 'keydown']

        print("KEYDOWN EVENTS:", len(keydown_events))

        if len(keydown_events) < 2:
            return None

        intervals = []
        for i in range(1, len(keydown_events)):
            interval = (keydown_events[i]['timestamp'] - keydown_events[i-1]['timestamp']) / 1000.0
            intervals.append(interval)

        if len(intervals) == 0:
            return None

        intervals_array = np.array(intervals)

        duration = (keydown_events[-1]['timestamp'] - keydown_events[0]['timestamp']) / 1000.0
        if duration <= 0:
            duration = 1.0

        char_count = sum(1 for k in keystrokes
                         if k.get('event_type') == 'keydown'
                         and not k.get('is_special', False)
                         and not k.get('is_backspace', False))

        backspace_count = sum(1 for k in keystrokes if k.get('is_backspace', False))

        features = {
            'typing_speed': char_count / duration if duration > 0 else 0,
            'avg_pause_duration': float(np.mean(intervals_array)),
            'pause_variance': float(np.var(intervals_array)),
            'backspace_rate': backspace_count / len(keystrokes) if len(keystrokes) > 0 else 0,
            'error_rate': self._calculate_error_rate(keystrokes),
            'burst_typing_ratio': sum(1 for i in intervals if i < 0.15) / len(intervals),
            'long_pause_ratio': sum(1 for i in intervals if i > 1.0) / len(intervals),
            'typing_rhythm_variance': float(np.std(intervals_array)),
        }

        # 🔧 Add missing temporal features (required for trained model)
        now = datetime.now()
        features['hour_of_day'] = now.hour
        features['time_period'] = 0
        features['is_weekend'] = now.weekday() >= 5

        return features

    def _calculate_error_rate(self, keystrokes):
        if len(keystrokes) < 2:
            return 0.0

        error_count = 0
        for i in range(1, len(keystrokes)):
            if (keystrokes[i].get('is_backspace', False) and
                keystrokes[i-1].get('is_backspace', False)):
                error_count += 1

        return error_count / len(keystrokes)

    def predict(self):
        features = self.calculate_features()

        if features is None:
            return None

        buffer_size = len(self.keystroke_buffer)

        if buffer_size < 30:
            confidence_penalty = 0.8
        elif buffer_size < 50:
            confidence_penalty = 0.9
        else:
            confidence_penalty = 1.0

        feature_vector = np.array([
            features.get(fname, 0.0) for fname in self.feature_names
        ]).reshape(1, -1)

        feature_vector_scaled = self.scaler.transform(feature_vector)

        prediction = self.model.predict(feature_vector_scaled)[0]
        probabilities = self.model.predict_proba(feature_vector_scaled)[0]

        confidence = float(max(probabilities)) * confidence_penalty

        class_probabilities = {
            class_name: float(prob)
            for class_name, prob in zip(self.model.classes_, probabilities)
        }

        return {
            'state': prediction,
            'confidence': confidence,
            'probabilities': class_probabilities,
            'features': features
        }


predictor = RealTimePredictor()


@app.route('/')
def index():
    return render_template('real_time_monitor.html')


@app.route('/api/init', methods=['GET'])
def initialize():
    success = predictor.load_model()

    if success:
        return jsonify({'status': 'success'})
    else:
        return jsonify({'status': 'error'}), 500


@app.route('/api/keystroke', methods=['POST'])
def receive_keystroke():
    try:
        data = request.json
        predictor.add_keystroke(data)
        return jsonify({'status': 'success'})
    except Exception as e:
        logger.error(f"Error receiving keystroke: {str(e)}")
        return jsonify({'status': 'error'}), 500


@app.route('/api/predict', methods=['GET'])
def get_prediction():
    try:
        result = predictor.predict()

        if result is None:
            return jsonify({
                'status': 'waiting',
                'buffer_size': len(predictor.keystroke_buffer)
            })

        state = result['state']
        confidence = result['confidence']

        feedback = None
        if confidence >= REALTIME_CONFIG['prediction_threshold']:
            feedback = random.choice(FEEDBACK_MESSAGES[state])

        return jsonify({
            'status': 'success',
            'prediction': {
                'state': state,
                'confidence': confidence,
                'probabilities': result['probabilities'],
                'feedback': feedback,
                'features': result['features']
            }
        })

    except Exception as e:
        logger.error(f"Error making prediction: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/reset', methods=['POST'])
def reset_buffer():
    predictor.keystroke_buffer.clear()
    return jsonify({'status': 'success'})


if __name__ == '__main__':
    if not MODEL_PATH.exists():
        logger.error("Model not found. Train first.")
        sys.exit(1)

    app.run(
        host=REALTIME_CONFIG['host'],
        port=REALTIME_CONFIG['port'],
        debug=REALTIME_CONFIG['debug']
    )