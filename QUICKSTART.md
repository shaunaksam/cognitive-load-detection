# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Option 1: Quick Demo with Synthetic Data (Recommended for First Time)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run quickstart (generates data, trains model)
python main.py --quickstart

# 3. Launch real-time monitor
python main.py --monitor
```

Then open your browser to `http://localhost:5001` and start typing!

---

### Option 2: Full Pipeline with Real Data Collection

#### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

#### Step 2: Collect Training Data
```bash
# Start data collection server
python main.py --collect

# Or directly:
python src/data_collection/app.py
```

Open `http://localhost:5000` in your browser and:
1. Select your mental state (focused/stressed/fatigued)
2. Complete the typing task
3. Repeat for each state (minimum 20 sessions per state recommended)

#### Step 3: Extract Features
```bash
python main.py --extract

# Or directly:
python src/feature_extraction/extract_features.py
```

#### Step 4: Train Model
```bash
python main.py --train

# Or directly:
python src/models/train_model.py
```

#### Step 5: Run Real-time Detection
```bash
python main.py --monitor

# Or directly:
python src/real_time/monitor.py
```

Open `http://localhost:5001` and type naturally to see your cognitive state detected in real-time!

---

## 📊 Check System Status

```bash
python main.py --status
```

This shows:
- Number of training sessions collected
- Dataset status
- Model training status

---

## 🧪 Run Tests

```bash
python tests/test_system.py

# Or with pytest
pytest tests/
```

---

## 📈 Analyze Data

Open the Jupyter notebook for exploratory analysis:

```bash
jupyter notebook notebooks/exploratory_analysis.ipynb
```

---

## 🎯 Usage Examples

### Generate More Synthetic Data
```bash
python main.py --generate
```

### Re-train Model with New Data
```bash
python main.py --extract
python main.py --train
```

### Make Predictions Programmatically
```python
from src.models.predictor import CognitiveStatePredictor

predictor = CognitiveStatePredictor()
predictor.load_model()

features = {
    'typing_speed': 4.5,
    'avg_pause_duration': 200.0,
    'pause_variance': 5000.0,
    'backspace_rate': 0.05,
    'error_rate': 0.02,
    'burst_typing_ratio': 0.3,
    'long_pause_ratio': 0.1,
    'typing_rhythm_variance': 80.0,
}

result = predictor.predict(features)
print(f"State: {result['state']}, Confidence: {result['confidence']:.2%}")
```

---

## 🔧 Troubleshooting

### "Model not found" error
- Run `python main.py --quickstart` to set up with synthetic data
- Or collect data and train: `python main.py --collect`, then `--extract`, then `--train`

### "No training data found" error
- Collect data using `python main.py --collect`
- Or generate synthetic data: `python main.py --generate`

### Port already in use
- Data collection uses port 5000
- Real-time monitor uses port 5001
- Kill existing processes or change ports in `config/settings.py`

### ImportError or ModuleNotFoundError
- Make sure you installed dependencies: `pip install -r requirements.txt`
- Check Python version: `python --version` (requires 3.10+)

---

## 📝 Project Structure

```
cognitive-load-detection/
├── main.py                      # Main launcher
├── config/
│   └── settings.py             # Configuration
├── src/
│   ├── data_collection/        # Data collection app
│   ├── feature_extraction/     # Feature extraction
│   ├── models/                 # ML models
│   └── real_time/              # Real-time monitoring
├── data/
│   ├── raw/                    # Raw keystroke data
│   ├── processed/              # Processed features
│   └── models/                 # Trained models
├── static/                     # Web assets (CSS, JS)
├── templates/                  # HTML templates
├── notebooks/                  # Jupyter notebooks
└── tests/                      # Unit tests
```

---

## 💡 Tips

1. **Data Quality**: More diverse training data = better model
2. **Balanced Dataset**: Collect similar amounts of data for each state
3. **Multiple Users**: Train on multiple users for better generalization
4. **Session Length**: 30-60 seconds per session is optimal
5. **Realistic Conditions**: Collect data in realistic usage scenarios

---

## 🎓 Next Steps

1. Collect more training data from different users
2. Experiment with additional features
3. Try other ML models (SVM, Logistic Regression)
4. Deploy as a browser extension or desktop app
5. Add more cognitive states (e.g., distracted, confused)

---

## 📚 Learn More

- See `README.md` for full documentation
- Check research papers in project description
- Explore code with detailed comments
- Run Jupyter notebooks for analysis

---

## ✨ Have Fun!

This is a research project for behavioral ML. Experiment, learn, and build something amazing!
