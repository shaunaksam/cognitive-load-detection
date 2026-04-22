"""
User Personalization Module
Addresses research gap: Individual typing style adaptation
"""

import numpy as np
import joblib
from pathlib import Path
from collections import deque

class PersonalizedPredictor:
    def __init__(self, user_id='default'):
        self.user_id = user_id
        self.baseline_data = deque(maxlen=1000)  # Last 1000 keystrokes
        self.user_profile = None
        self.calibration_complete = False
        
    def add_to_baseline(self, features):
        """Collect baseline typing data"""
        self.baseline_data.append(features)
        
        # After 200 keystrokes, create user profile
        if len(self.baseline_data) >= 200 and not self.calibration_complete:
            self._create_user_profile()
    
    def _create_user_profile(self):
        """Create personalized baseline from collected data"""
        # Calculate user's normal typing patterns
        typing_speeds = [f['typing_speed'] for f in self.baseline_data]
        pause_durations = [f['avg_pause_duration'] for f in self.baseline_data]
        
        self.user_profile = {
            'baseline_speed': np.mean(typing_speeds),
            'baseline_pause': np.mean(pause_durations),
            'speed_std': np.std(typing_speeds),
            'pause_std': np.std(pause_durations),
        }
        
        self.calibration_complete = True
        print(f"✓ User profile calibrated for {self.user_id}")
    
    def normalize_features(self, features):
        """Normalize features based on user's baseline"""
        if not self.calibration_complete:
            return features  # Use raw features during calibration
        
        # Z-score normalization based on user's baseline
        normalized = features.copy()
        
        normalized['typing_speed'] = (
            (features['typing_speed'] - self.user_profile['baseline_speed']) 
            / self.user_profile['speed_std']
        )
        
        normalized['avg_pause_duration'] = (
            (features['avg_pause_duration'] - self.user_profile['baseline_pause']) 
            / self.user_profile['pause_std']
        )
        
        return normalized