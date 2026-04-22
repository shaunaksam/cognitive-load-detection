"""
Unit Tests for Cognitive Load Detection System
"""

import unittest
import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.feature_extraction.extract_features import KeystrokeFeatureExtractor
from src.models.predictor import CognitiveStatePredictor


class TestFeatureExtraction(unittest.TestCase):
    """Test feature extraction functionality"""
    
    def setUp(self):
        self.extractor = KeystrokeFeatureExtractor()
        
        # Sample keystroke data
        self.sample_keystrokes = [
            {'timestamp': 1000, 'key': 'a', 'event_type': 'keydown', 
             'is_backspace': False, 'is_special': False},
            {'timestamp': 1100, 'key': 'a', 'event_type': 'keyup', 
             'is_backspace': False, 'is_special': False},
            {'timestamp': 1200, 'key': 'b', 'event_type': 'keydown', 
             'is_backspace': False, 'is_special': False},
            {'timestamp': 1300, 'key': 'b', 'event_type': 'keyup', 
             'is_backspace': False, 'is_special': False},
            {'timestamp': 1400, 'key': 'c', 'event_type': 'keydown', 
             'is_backspace': False, 'is_special': False},
            {'timestamp': 1500, 'key': 'c', 'event_type': 'keyup', 
             'is_backspace': False, 'is_special': False},
        ]
    
    def test_inter_key_intervals(self):
        """Test calculation of inter-key intervals"""
        intervals = self.extractor.calculate_inter_key_intervals(self.sample_keystrokes)
        
        # Should have 2 intervals for 3 keydown events
        self.assertEqual(len(intervals), 2)
        # Intervals should be 200ms each
        self.assertEqual(intervals[0], 200)
        self.assertEqual(intervals[1], 200)
    
    def test_typing_speed(self):
        """Test typing speed calculation"""
        speed = self.extractor.calculate_typing_speed(self.sample_keystrokes, 0.5)
        
        # 3 characters in 0.5 seconds = 6 chars/sec
        self.assertEqual(speed, 6.0)
    
    def test_backspace_rate(self):
        """Test backspace rate calculation"""
        # Add a backspace
        keystrokes_with_backspace = self.sample_keystrokes + [
            {'timestamp': 1600, 'key': 'Backspace', 'event_type': 'keydown',
             'is_backspace': True, 'is_special': False}
        ]
        
        rate = self.extractor.calculate_backspace_rate(keystrokes_with_backspace)
        
        # 1 backspace out of 7 keystrokes
        self.assertAlmostEqual(rate, 1/7, places=2)
    
    def test_pause_metrics(self):
        """Test pause metrics calculation"""
        intervals = [100, 200, 300, 400, 1500]  # One long pause
        
        metrics = self.extractor.calculate_pause_metrics(intervals)
        
        self.assertIn('avg_pause_duration', metrics)
        self.assertIn('pause_variance', metrics)
        self.assertIn('long_pause_ratio', metrics)
        
        # Check long pause ratio (1 out of 5 > 1000ms)
        self.assertEqual(metrics['long_pause_ratio'], 0.2)


class TestSessionFeatureExtraction(unittest.TestCase):
    """Test full session feature extraction"""
    
    def setUp(self):
        self.extractor = KeystrokeFeatureExtractor()
        
        # Create a sample session
        self.sample_session = {
            'session_id': 'test_001',
            'user_id': 'test_user',
            'cognitive_state': 'focused',
            'start_time': '2024-01-01T10:00:00',
            'end_time': '2024-01-01T10:00:30',
            'keystrokes': [
                {'timestamp': t, 'key': 'a', 'event_type': 'keydown',
                 'is_backspace': False, 'is_special': False}
                for t in range(1000, 1000 + 30*100, 100)
            ],
            'statistics': {'duration_seconds': 30}
        }
    
    def test_extract_features_from_session(self):
        """Test extracting features from a complete session"""
        features = self.extractor.extract_features_from_session(self.sample_session)
        
        # Check that all expected features are present
        expected_features = [
            'typing_speed', 'avg_pause_duration', 'pause_variance',
            'backspace_rate', 'error_rate', 'burst_typing_ratio',
            'long_pause_ratio', 'typing_rhythm_variance'
        ]
        
        for feature_name in expected_features:
            self.assertIn(feature_name, features)
            self.assertIsInstance(features[feature_name], (int, float))


class TestPredictor(unittest.TestCase):
    """Test prediction functionality"""
    
    def test_feature_vector_creation(self):
        """Test creating feature vector from dict"""
        feature_names = ['typing_speed', 'avg_pause_duration', 'backspace_rate']
        
        features_dict = {
            'typing_speed': 5.0,
            'avg_pause_duration': 200.0,
            'backspace_rate': 0.05,
        }
        
        # Create vector
        vector = np.array([features_dict[fname] for fname in feature_names])
        
        self.assertEqual(len(vector), 3)
        self.assertEqual(vector[0], 5.0)
        self.assertEqual(vector[1], 200.0)
        self.assertEqual(vector[2], 0.05)


class TestDataValidation(unittest.TestCase):
    """Test data validation"""
    
    def test_valid_cognitive_states(self):
        """Test that cognitive states are valid"""
        from config.settings import COGNITIVE_STATES
        
        valid_states = ['focused', 'stressed', 'fatigued']
        
        self.assertEqual(set(COGNITIVE_STATES), set(valid_states))
    
    def test_feature_config(self):
        """Test feature configuration"""
        from config.settings import FEATURE_CONFIG
        
        self.assertIn('window_size', FEATURE_CONFIG)
        self.assertIn('min_keystrokes', FEATURE_CONFIG)
        
        # Check reasonable values
        self.assertGreater(FEATURE_CONFIG['window_size'], 0)
        self.assertGreater(FEATURE_CONFIG['min_keystrokes'], 0)


def run_tests():
    """Run all tests"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestFeatureExtraction))
    suite.addTests(loader.loadTestsFromTestCase(TestSessionFeatureExtraction))
    suite.addTests(loader.loadTestsFromTestCase(TestPredictor))
    suite.addTests(loader.loadTestsFromTestCase(TestDataValidation))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    print("\n" + "="*70)
    print("RUNNING UNIT TESTS")
    print("="*70 + "\n")
    
    success = run_tests()
    
    print("\n" + "="*70)
    if success:
        print("✓ ALL TESTS PASSED")
    else:
        print("✗ SOME TESTS FAILED")
    print("="*70 + "\n")
    
    sys.exit(0 if success else 1)
