#!/usr/bin/env python3
"""
Main Launcher for Cognitive Load Detection System
Provides easy access to all system components
"""

import sys
import argparse
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))


def print_banner():
    """Print application banner"""
    print("\n" + "="*70)
    print(" "*15 + "🧠 COGNITIVE LOAD DETECTION SYSTEM")
    print("="*70)
    print("\nMachine Learning-based Mental State Detection from Typing Patterns")
    print("="*70 + "\n")


def check_setup():
    """Check if system is properly set up"""
    from config.settings import RAW_DATA_DIR, PROCESSED_DATA_DIR, MODEL_DIR
    
    issues = []
    
    # Check if data directory exists
    if not RAW_DATA_DIR.exists():
        issues.append(f"Data directory not found: {RAW_DATA_DIR}")
    
    # Check if any data exists
    if RAW_DATA_DIR.exists():
        session_files = list(RAW_DATA_DIR.glob('session_*.json'))
        if len(session_files) == 0:
            issues.append("No training data found. Collect data or generate samples.")
    
    # Check if model exists
    from config.settings import MODEL_PATH
    if not MODEL_PATH.exists():
        issues.append("Trained model not found. Train the model first.")
    
    return issues


def launch_data_collection():
    """Launch data collection web app"""
    print("Starting Data Collection Server...\n")
    from src.data_collection.app import app
    from config.settings import DATA_COLLECTION
    
    app.run(
        host=DATA_COLLECTION['host'],
        port=DATA_COLLECTION['port'],
        debug=DATA_COLLECTION['debug']
    )


def generate_sample_data():
    """Generate synthetic sample data"""
    print("Generating Synthetic Data...\n")
    from src.data_collection.generate_sample_data import SyntheticDataGenerator
    
    generator = SyntheticDataGenerator()
    generator.generate_dataset(sessions_per_state=30)


def extract_features():
    """Extract features from collected data"""
    print("Extracting Features...\n")
    from src.feature_extraction.extract_features import extract_features_from_all_sessions
    
    df = extract_features_from_all_sessions()
    print(f"\n✓ Features extracted: {df.shape[0]} sessions")


def train_model():
    """Train the ML model"""
    print("Training Model...\n")
    from src.models.train_model import train_and_evaluate_model
    
    model, results = train_and_evaluate_model()
    print(f"\n✓ Model trained with accuracy: {results['accuracy']:.4f}")


def launch_monitor():
    """Launch real-time monitoring"""
    print("Starting Real-time Monitor...\n")
    
    # Check if model exists
    from config.settings import MODEL_PATH
    if not MODEL_PATH.exists():
        print("\n❌ ERROR: Model not found!")
        print("\nPlease complete these steps first:")
        print("  1. Collect data: python main.py --collect")
        print("  2. Extract features: python main.py --extract")
        print("  3. Train model: python main.py --train")
        print("\nOr use: python main.py --quickstart (generates sample data)\n")
        return
    
    from src.real_time.monitor import app
    from config.settings import REALTIME_CONFIG
    
    app.run(
        host=REALTIME_CONFIG['host'],
        port=REALTIME_CONFIG['port'],
        debug=REALTIME_CONFIG['debug']
    )


def quickstart():
    """Quick setup with synthetic data"""
    print("QUICKSTART MODE - Setting up with synthetic data\n")
    
    print("Step 1/3: Generating synthetic data...")
    generate_sample_data()
    
    print("\nStep 2/3: Extracting features...")
    extract_features()
    
    print("\nStep 3/3: Training model...")
    train_model()
    
    print("\n" + "="*70)
    print("✓ QUICKSTART COMPLETE!")
    print("="*70)
    print("\nYou can now run the real-time monitor:")
    print("  python main.py --monitor")
    print("\nOr access the web interfaces:")
    print("  Data Collection: http://localhost:5000")
    print("  Real-time Monitor: http://localhost:5001")
    print("="*70 + "\n")


def show_status():
    """Show system status"""
    print("SYSTEM STATUS\n")
    
    from config.settings import RAW_DATA_DIR, MODEL_PATH, PROCESSED_DATA_DIR
    
    # Check data
    session_files = list(RAW_DATA_DIR.glob('session_*.json'))
    print(f"📁 Training Sessions: {len(session_files)}")
    
    if len(session_files) > 0:
        import json
        states = {}
        for f in session_files:
            with open(f) as file:
                data = json.load(file)
                state = data.get('cognitive_state', 'unknown')
                states[state] = states.get(state, 0) + 1
        
        for state, count in states.items():
            print(f"   - {state}: {count}")
    
    # Check features
    feature_file = PROCESSED_DATA_DIR / 'features_dataset.csv'
    if feature_file.exists():
        import pandas as pd
        df = pd.read_csv(feature_file)
        print(f"\n📊 Features Dataset: {df.shape[0]} samples, {df.shape[1]} features")
    else:
        print(f"\n📊 Features Dataset: Not generated yet")
    
    # Check model
    if MODEL_PATH.exists():
        print(f"\n🤖 Model: Trained ✓")
        print(f"   Location: {MODEL_PATH}")
    else:
        print(f"\n🤖 Model: Not trained yet")
    
    print("\n" + "="*70)
    issues = check_setup()
    if issues:
        print("\n⚠️  SETUP ISSUES:")
        for issue in issues:
            print(f"  - {issue}")
        print("\nRun: python main.py --quickstart")
    else:
        print("\n✓ System ready!")
        print("\nRun: python main.py --monitor")
    print("="*70 + "\n")


def main():
    """Main entry point"""
    print_banner()
    
    parser = argparse.ArgumentParser(
        description="Cognitive Load Detection System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --quickstart          # Quick setup with synthetic data
  python main.py --collect             # Start data collection
  python main.py --monitor             # Start real-time monitoring
  python main.py --status              # Show system status
        """
    )
    
    parser.add_argument('--quickstart', action='store_true',
                       help='Quick setup with synthetic data')
    parser.add_argument('--collect', action='store_true',
                       help='Start data collection web interface')
    parser.add_argument('--generate', action='store_true',
                       help='Generate synthetic sample data')
    parser.add_argument('--extract', action='store_true',
                       help='Extract features from collected data')
    parser.add_argument('--train', action='store_true',
                       help='Train the ML model')
    parser.add_argument('--monitor', action='store_true',
                       help='Launch real-time monitoring')
    parser.add_argument('--status', action='store_true',
                       help='Show system status')
    
    args = parser.parse_args()
    
    # If no arguments, show status and help
    if len(sys.argv) == 1:
        show_status()
        parser.print_help()
        return
    
    # Execute requested action
    if args.quickstart:
        quickstart()
    elif args.collect:
        launch_data_collection()
    elif args.generate:
        generate_sample_data()
    elif args.extract:
        extract_features()
    elif args.train:
        train_model()
    elif args.monitor:
        launch_monitor()
    elif args.status:
        show_status()


if __name__ == '__main__':
    main()
