"""
Feature Extraction Module
Extracts behavioral features from keystroke data
"""

import json
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, List, Tuple
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config.settings import FEATURE_CONFIG, RAW_DATA_DIR, PROCESSED_DATA_DIR
import logging

logger = logging.getLogger(__name__)


class KeystrokeFeatureExtractor:
    """Extract behavioral features from keystroke sequences"""
    
    def __init__(self, window_size=30):
        self.window_size = window_size
        
    def calculate_inter_key_intervals(self, keystrokes: List[Dict]) -> List[float]:
        """Calculate time intervals between consecutive keystrokes"""
        intervals = []
        keydown_events = [k for k in keystrokes if k['event_type'] == 'keydown']
        
        for i in range(1, len(keydown_events)):
            interval = keydown_events[i]['timestamp'] - keydown_events[i-1]['timestamp']
            intervals.append(interval)
        
        return intervals
    
    def calculate_typing_speed(self, keystrokes: List[Dict], duration: float) -> float:
        """Calculate typing speed in characters per second"""
        if duration == 0:
            return 0.0
        
        char_count = sum(1 for k in keystrokes 
                        if k['event_type'] == 'keydown' 
                        and not k.get('is_special', False)
                        and not k.get('is_backspace', False))
        
        return char_count / duration if duration > 0 else 0.0
    
    def calculate_backspace_rate(self, keystrokes: List[Dict]) -> float:
        """Calculate ratio of backspaces to total keystrokes"""
        if len(keystrokes) == 0:
            return 0.0
        
        backspace_count = sum(1 for k in keystrokes if k.get('is_backspace', False))
        return backspace_count / len(keystrokes)
    
    def calculate_pause_metrics(self, intervals: List[float]) -> Dict[str, float]:
        """Calculate pause-related metrics"""
        if len(intervals) == 0:
            return {
                'avg_pause_duration': 0.0,
                'pause_variance': 0.0,
                'long_pause_ratio': 0.0
            }
        
        intervals_array = np.array(intervals)
        avg_pause = np.mean(intervals_array)
        pause_variance = np.var(intervals_array)
        
        long_pauses = sum(1 for i in intervals if i > 1000)
        long_pause_ratio = long_pauses / len(intervals)
        
        return {
            'avg_pause_duration': avg_pause,
            'pause_variance': pause_variance,
            'long_pause_ratio': long_pause_ratio
        }
    
    def calculate_burst_typing_ratio(self, intervals: List[float]) -> float:
        """Calculate ratio of fast typing bursts (intervals < 150ms)"""
        if len(intervals) == 0:
            return 0.0
        
        burst_count = sum(1 for i in intervals if i < 150)
        return burst_count / len(intervals)
    
    def calculate_typing_rhythm_variance(self, intervals: List[float]) -> float:
        """Calculate variance in typing rhythm"""
        if len(intervals) < 2:
            return 0.0
        
        return float(np.std(intervals))
    
    def calculate_error_rate(self, keystrokes: List[Dict]) -> float:
        """Estimate error rate based on backspace patterns"""
        if len(keystrokes) < 2:
            return 0.0
        
        error_count = 0
        for i in range(1, len(keystrokes)):
            if (keystrokes[i].get('is_backspace', False) and 
                keystrokes[i-1].get('is_backspace', False)):
                error_count += 1
        
        return error_count / len(keystrokes)

    def _get_time_period(self, hour):
        """Categorize time of day"""
        if 6 <= hour < 12:
            return 0
        elif 12 <= hour < 14:
            return 1
        elif 14 <= hour < 18:
            return 2
        elif 18 <= hour < 22:
            return 3
        else:
            return 4
    
    def extract_features_from_session(self, session_data: Dict) -> Dict[str, float]:
        """Extract all features from a single session"""
        keystrokes = session_data.get('keystrokes', [])
        
        if len(keystrokes) < FEATURE_CONFIG['min_keystrokes']:
            logger.warning(f"Session has too few keystrokes: {len(keystrokes)}")
            return None
        
        start_time = session_data.get('start_time')
        end_time = session_data.get('end_time')
        
        if start_time and end_time:
            from datetime import datetime
            start = datetime.fromisoformat(start_time)
            end = datetime.fromisoformat(end_time)
            duration = (end - start).total_seconds()
        else:
            duration = session_data.get('statistics', {}).get('duration_seconds', 1.0)
        
        intervals = self.calculate_inter_key_intervals(keystrokes)
        pause_metrics = self.calculate_pause_metrics(intervals)
        
        features = {
            'session_id': session_data.get('session_id'),
            'user_id': session_data.get('user_id'),
            'cognitive_state': session_data.get('cognitive_state'),
            
            'typing_speed': self.calculate_typing_speed(keystrokes, duration),
            'avg_pause_duration': pause_metrics['avg_pause_duration'],
            'pause_variance': pause_metrics['pause_variance'],
            'long_pause_ratio': pause_metrics['long_pause_ratio'],
            'backspace_rate': self.calculate_backspace_rate(keystrokes),
            'error_rate': self.calculate_error_rate(keystrokes),
            'burst_typing_ratio': self.calculate_burst_typing_ratio(intervals),
            'typing_rhythm_variance': self.calculate_typing_rhythm_variance(intervals),
            
            'total_keystrokes': len(keystrokes),
            'duration_seconds': duration,
        }

        # ✅ Temporal features (fixed properly)
        if start_time:
            from datetime import datetime
            dt = datetime.fromisoformat(start_time)

            hour = dt.hour
            features['hour_of_day'] = hour
            features['time_period'] = self._get_time_period(hour)
            features['is_weekend'] = dt.weekday() >= 5
        
        return features


def extract_features_from_all_sessions(input_dir: Path = RAW_DATA_DIR,
                                       output_file: Path = None) -> pd.DataFrame:
    """Extract features from all session files and create dataset"""
    
    if output_file is None:
        output_file = PROCESSED_DATA_DIR / 'features_dataset.csv'
    
    extractor = KeystrokeFeatureExtractor()
    all_features = []
    
    session_files = list(input_dir.glob('session_*.json'))
    logger.info(f"Found {len(session_files)} session files")
    
    for filepath in session_files:
        try:
            with open(filepath, 'r') as f:
                session_data = json.load(f)
            
            features = extractor.extract_features_from_session(session_data)
            
            if features is not None:
                all_features.append(features)
        
        except Exception as e:
            logger.error(f"Error processing {filepath}: {str(e)}")
    
    df = pd.DataFrame(all_features)
    
    logger.info(f"Extracted features from {len(df)} sessions")
    logger.info(f"Feature columns: {list(df.columns)}")
    logger.info(f"\nClass distribution:\n{df['cognitive_state'].value_counts()}")
    
    df.to_csv(output_file, index=False)
    logger.info(f"Saved features dataset to {output_file}")
    
    return df


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger.info("Starting feature extraction...")
    df = extract_features_from_all_sessions()
    
    print("\n" + "="*50)
    print("Feature Extraction Complete!")
    print("="*50)
    print(f"\nDataset shape: {df.shape}")
    print(f"\nFeatures: {list(df.columns)}")
    print(f"\nFirst few rows:\n{df.head()}")
    print(f"\nSummary statistics:\n{df.describe()}")