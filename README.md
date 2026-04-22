# Cognitive Load Detection from Typing Patterns

## 🧠 Project Overview

A machine learning-based system that detects cognitive load (focused, stressed, or fatigued states) by analyzing typing behavior in real-time. This system provides non-intrusive monitoring of mental workload during digital work and learning.

## 🎯 Features

- **Real-time Typing Monitoring**: Captures keystroke dynamics during normal text input
- **Behavioral Feature Extraction**: Analyzes typing speed, pause duration, error rate, backspace frequency
- **ML-based Classification**: Predicts cognitive state (Focused, Stressed, Fatigued)
- **Live Dashboard**: Real-time visualization of cognitive state
- **Adaptive Feedback**: Provides recommendations based on detected state
- **Data Collection Interface**: Web-based tool for gathering labeled training data

## 🏗️ Architecture

```
cognitive-load-detection/
├── src/
│   ├── data_collection/      # Web interface for collecting typing data
│   ├── feature_extraction/   # Extract features from keystroke data
│   ├── models/               # ML model training and evaluation
│   └── real_time/            # Real-time detection system
├── data/
│   ├── raw/                  # Raw keystroke logs
│   ├── processed/            # Processed feature datasets
│   └── models/               # Trained model files
├── static/                   # CSS and JavaScript files
├── templates/                # HTML templates
├── notebooks/                # Jupyter notebooks for analysis
├── tests/                    # Unit tests
└── config/                   # Configuration files
```

## 📋 Requirements

- Python 3.10+
- Flask (web framework)
- scikit-learn (ML models)
- pandas, numpy (data processing)
- matplotlib, seaborn (visualization)

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or navigate to project directory
cd cognitive-load-detection

# Install dependencies
pip install -r requirements.txt
```

### 2. Collect Training Data

```bash
# Start data collection server
python src/data_collection/app.py

# Open browser to http://localhost:5000
# Complete typing tasks under different conditions
```

### 3. Train Model

```bash
# Extract features from collected data
python src/feature_extraction/extract_features.py

# Train the model
python src/models/train_model.py
```

### 4. Run Real-time Detection

```bash
# Start real-time monitoring
python src/real_time/monitor.py

# Open browser to http://localhost:5001
# Type normally and see cognitive state predictions
```

## 📊 How It Works

### Data Collection Phase
1. Users perform typing tasks under controlled conditions:
   - **Focused**: Normal, relaxed typing
   - **Stressed**: Time-pressured typing tasks
   - **Fatigued**: Extended typing sessions
2. System records keystroke timestamps and actions
3. Users label their perceived cognitive state

### Feature Extraction
- **Typing Speed**: Characters per second, words per minute
- **Pause Duration**: Time between keystrokes
- **Error Rate**: Frequency of backspaces and corrections
- **Rhythm Metrics**: Variance in typing intervals
- **Correction Behavior**: Patterns in error correction

### Model Training
- Random Forest classifier trained on extracted features
- Cross-validation for robust performance
- Feature importance analysis
- Model saved for real-time inference

### Real-time Detection
- Continuous monitoring of typing behavior
- Sliding window feature calculation
- Live cognitive state prediction
- Adaptive feedback generation

## 📈 Expected Performance

Based on research literature:
- **Accuracy**: 75-85% for 3-class classification
- **Response Time**: <100ms for real-time prediction
- **Feature Importance**: Typing speed and pause duration most predictive

## 🔬 Research References

1. Zhang, Y., Li, X., and Wang, H. (2024) - "Cognitive Load Detection Using Keystroke Dynamics and Machine Learning" - IEEE Access
2. Kumar, R., and Singh, P. (2025) - "Real-Time Mental Fatigue Detection Based on Typing Behavior" - IJHCS
3. Huang, T., Zhao, L., and Chen, Y. (2025) - "Feature Engineering for Cognitive State Classification" - ACM TIIS

## 🛠️ Development

### Adding New Models

See `src/models/` directory. Currently supports Random Forest. To add SVM or Logistic Regression:
- Implement in `train_model.py`
- Update model comparison in `model_comparison.py`

### Customizing Features

Edit `src/feature_extraction/feature_calculator.py` to add new behavioral metrics.

### Testing

```bash
python -m pytest tests/
```

## 📝 Usage Examples

### Collect Data for Specific State
```python
from src.data_collection.collector import KeystrokeCollector

collector = KeystrokeCollector()
collector.start_session(state='focused', task='Normal typing task')
```

### Extract Features
```python
from src.feature_extraction.extract_features import extract_all_features

features = extract_all_features('data/raw/session_001.json')
```

### Predict Cognitive State
```python
from src.models.predictor import CognitiveStatePredictor

predictor = CognitiveStatePredictor()
predictor.load_model('data/models/random_forest_model.pkl')
state = predictor.predict(typing_features)
```

## 🎓 Applications

- **Educational Platforms**: Detect student fatigue during online learning
- **Workplace Monitoring**: Identify stress in remote work environments
- **Accessibility Tools**: Adapt interfaces based on user mental state
- **Productivity Apps**: Suggest breaks at optimal times

## 📧 Contact & Contributing

This is a research project for behavioral ML. Contributions welcome!

## 📄 License

MIT License - Free for academic and commercial use
