"""
Sample Data Generator
Generates synthetic keystroke data for testing when real data is unavailable
"""

import json
import random
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import RAW_DATA_DIR, COGNITIVE_STATES


class SyntheticDataGenerator:
    """Generate synthetic keystroke data for testing"""
    
    def __init__(self):
        self.sample_texts = [
            "The quick brown fox jumps over the lazy dog near the riverbank.",
            "Machine learning enables computers to learn from data without explicit programming.",
            "Artificial intelligence transforms how we interact with technology every day.",
            "Data science reveals patterns hidden in large amounts of information.",
            "Neural networks are inspired by the structure of the human brain.",
        ]
        
        # Characteristic patterns for each cognitive state
        self.state_patterns = {
            'focused': {
                'typing_speed_range': (3.5, 5.5),  # chars/sec
                'pause_mean': (150, 250),  # ms
                'pause_std': (50, 100),
                'backspace_rate': (0.02, 0.08),
                'error_rate': (0.01, 0.05),
            },
            'stressed': {
                'typing_speed_range': (5.0, 8.0),  # faster
                'pause_mean': (80, 150),  # shorter pauses
                'pause_std': (100, 200),  # more variance
                'backspace_rate': (0.10, 0.20),  # more errors
                'error_rate': (0.08, 0.15),
            },
            'fatigued': {
                'typing_speed_range': (2.0, 3.5),  # slower
                'pause_mean': (250, 400),  # longer pauses
                'pause_std': (150, 300),  # inconsistent
                'backspace_rate': (0.05, 0.12),
                'error_rate': (0.05, 0.10),
            }
        }
    
    def generate_session(self, state='focused', user_id='synthetic_user'):
        """Generate a synthetic typing session"""
        
        text = random.choice(self.sample_texts)
        patterns = self.state_patterns[state]
        
        # Generate typing parameters
        chars_per_sec = random.uniform(*patterns['typing_speed_range'])
        pause_mean = random.uniform(*patterns['pause_mean'])
        pause_std = random.uniform(*patterns['pause_std'])
        backspace_rate = random.uniform(*patterns['backspace_rate'])
        
        keystrokes = []
        current_time = datetime.now()
        
        for i, char in enumerate(text):
            # Add some backspaces randomly
            if random.random() < backspace_rate and i > 0:
                # Add backspace keystroke
                current_time += timedelta(milliseconds=random.uniform(50, 200))
                keystrokes.append({
                    'timestamp': int(current_time.timestamp() * 1000),
                    'key': 'Backspace',
                    'key_code': 8,
                    'event_type': 'keydown',
                    'is_backspace': True,
                    'is_special': False,
                })
                current_time += timedelta(milliseconds=random.uniform(50, 100))
                keystrokes.append({
                    'timestamp': int(current_time.timestamp() * 1000),
                    'key': 'Backspace',
                    'key_code': 8,
                    'event_type': 'keyup',
                    'is_backspace': True,
                    'is_special': False,
                })
            
            # Add pause before character
            pause_duration = max(10, np.random.normal(pause_mean, pause_std))
            current_time += timedelta(milliseconds=pause_duration)
            
            # Keydown event
            keystrokes.append({
                'timestamp': int(current_time.timestamp() * 1000),
                'key': char,
                'key_code': ord(char) if char.isalnum() else 32,
                'event_type': 'keydown',
                'is_backspace': False,
                'is_special': not char.isalnum() and char != ' ',
            })
            
            # Dwell time
            dwell_time = random.uniform(30, 120)
            current_time += timedelta(milliseconds=dwell_time)
            
            # Keyup event
            keystrokes.append({
                'timestamp': int(current_time.timestamp() * 1000),
                'key': char,
                'key_code': ord(char) if char.isalnum() else 32,
                'event_type': 'keyup',
                'is_backspace': False,
                'is_special': not char.isalnum() and char != ' ',
                'dwell_time': dwell_time,
            })
        
        # Create session data
        session_id = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        start_time = datetime.now()
        end_time = current_time
        
        session_data = {
            'session_id': session_id,
            'user_id': user_id,
            'cognitive_state': state,
            'task_text': text,
            'start_time': start_time.isoformat(),
            'end_time': end_time.isoformat(),
            'keystrokes': keystrokes,
            'typed_text': text,
            'metadata': {
                'synthetic': True,
                'generator_version': '1.0'
            },
            'statistics': {
                'total_keystrokes': len(keystrokes),
                'backspace_count': sum(1 for k in keystrokes if k.get('is_backspace')),
                'duration_seconds': (end_time - start_time).total_seconds(),
            }
        }
        
        return session_data
    
    def generate_dataset(self, sessions_per_state=30):
        """Generate a complete synthetic dataset"""
        
        print(f"Generating {sessions_per_state} sessions per state...")
        
        generated_count = 0
        
        for state in COGNITIVE_STATES:
            print(f"\nGenerating {state} sessions...")
            
            for i in range(sessions_per_state):
                session = self.generate_session(state=state)
                
                # Save to file
                filename = f"session_{session['session_id']}.json"
                filepath = RAW_DATA_DIR / filename
                
                with open(filepath, 'w') as f:
                    json.dump(session, f, indent=2)
                
                generated_count += 1
                
                if (i + 1) % 10 == 0:
                    print(f"  Generated {i + 1}/{sessions_per_state} sessions")
        
        print(f"\n✓ Generated {generated_count} synthetic sessions")
        print(f"  Saved to: {RAW_DATA_DIR}")
        
        return generated_count


if __name__ == '__main__':
    print("="*60)
    print("SYNTHETIC DATA GENERATOR")
    print("="*60)
    print("\nThis will generate synthetic keystroke data for testing.")
    print("Use this only if you don't have real data yet.\n")
    
    response = input("Generate synthetic data? (yes/no): ")
    
    if response.lower() in ['yes', 'y']:
        generator = SyntheticDataGenerator()
        
        sessions_per_state = input("\nSessions per state (default 30): ")
        sessions_per_state = int(sessions_per_state) if sessions_per_state else 30
        
        count = generator.generate_dataset(sessions_per_state=sessions_per_state)
        
        print("\n" + "="*60)
        print("NEXT STEPS:")
        print("="*60)
        print("1. Extract features:")
        print("   python src/feature_extraction/extract_features.py")
        print("\n2. Train model:")
        print("   python src/models/train_model.py")
        print("\n3. Run real-time monitor:")
        print("   python src/real_time/monitor.py")
        print("="*60)
    else:
        print("\nCancelled. Use real data collection instead:")
        print("  python src/data_collection/app.py")
