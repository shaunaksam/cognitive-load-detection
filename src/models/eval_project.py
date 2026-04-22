"""
Project Evaluation Script
Compare with literature benchmarks
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, 
    f1_score, confusion_matrix, classification_report
)
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config.settings import PROCESSED_DATA_DIR, MODEL_DIR

def load_data():
    """Load processed features"""
    data_path = PROCESSED_DATA_DIR / 'features_dataset.csv'
    df = pd.read_csv(data_path)
    
    feature_cols = [
        'typing_speed', 'avg_pause_duration', 'pause_variance',
        'backspace_rate', 'error_rate', 'burst_typing_ratio',
        'long_pause_ratio', 'typing_rhythm_variance'
    ]
    
    X = df[feature_cols].values
    y = df['cognitive_state'].values
    
    return X, y, feature_cols

def evaluate_models(X, y):
    """Compare multiple models like Zhang et al. (2024)"""
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Initialize models
    models = {
        'Random Forest': RandomForestClassifier(
            n_estimators=100, random_state=42
        ),
        'SVM (RBF)': SVC(
            kernel='rbf', probability=True, random_state=42
        ),
        'Logistic Regression': LogisticRegression(
            max_iter=1000, random_state=42
        )
    }
    
    results = {}
    
    for name, model in models.items():
        print(f"\nTraining {name}...")
        
        # Train
        model.fit(X_train, y_train)
        
        # Predict
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)
        
        # Calculate metrics
        results[name] = {
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred, average='weighted'),
            'recall': recall_score(y_test, y_pred, average='weighted'),
            'f1_score': f1_score(y_test, y_pred, average='weighted'),
            'predictions': y_pred,
            'probabilities': y_pred_proba,
            'confusion_matrix': confusion_matrix(y_test, y_pred),
            'model': model
        }
        
        # Cross-validation
        cv_scores = cross_val_score(model, X_train, y_train, cv=5)
        results[name]['cv_mean'] = cv_scores.mean()
        results[name]['cv_std'] = cv_scores.std()
        
        print(f"  Accuracy: {results[name]['accuracy']:.4f}")
        print(f"  F1-Score: {results[name]['f1_score']:.4f}")
        print(f"  CV Score: {results[name]['cv_mean']:.4f} ± {results[name]['cv_std']:.4f}")
    
    return results, y_test

def plot_comparison_with_literature(results):
    """Compare with Zhang et al. (2024) benchmarks"""
    
    # Literature benchmarks (from Zhang et al., 2024)
    literature_data = {
        'Random Forest': 0.784,
        'SVM (RBF)': 0.762,
        'Logistic Regression': 0.713,
        'Ensemble': 0.823
    }
    
    # Your project results
    your_data = {
        name: results[name]['accuracy'] 
        for name in results.keys()
    }
    
    # Create comparison plot
    fig, ax = plt.subplots(figsize=(12, 6))
    
    x = np.arange(len(literature_data))
    width = 0.35
    
    lit_values = list(literature_data.values())
    your_values = [your_data.get(k, 0) for k in literature_data.keys()]
    
    bars1 = ax.bar(x - width/2, lit_values, width, label='Zhang et al. (2024)', 
                   color='#667eea', alpha=0.8)
    bars2 = ax.bar(x + width/2, your_values[:len(x)], width, label='Your Project', 
                   color='#43e97b', alpha=0.8)
    
    ax.set_xlabel('Model', fontsize=12, fontweight='bold')
    ax.set_ylabel('Accuracy', fontsize=12, fontweight='bold')
    ax.set_title('Model Comparison: Your Project vs. Literature Benchmark', 
                 fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(literature_data.keys(), rotation=15, ha='right')
    ax.legend(fontsize=11)
    ax.grid(axis='y', alpha=0.3)
    ax.set_ylim([0.6, 0.9])
    
    # Add value labels on bars
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.3f}',
                   ha='center', va='bottom', fontsize=9)
    
    plt.tight_layout()
    plt.savefig(MODEL_DIR / 'literature_comparison.png', dpi=300, bbox_inches='tight')
    print(f"\n✓ Saved: {MODEL_DIR / 'literature_comparison.png'}")
    plt.close()

def plot_metrics_radar(results):
    """Radar chart for multi-metric comparison"""
    
    fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))
    
    metrics = ['Accuracy', 'Precision', 'Recall', 'F1-Score']
    angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False).tolist()
    angles += angles[:1]
    
    for name, data in results.items():
        values = [
            data['accuracy'],
            data['precision'],
            data['recall'],
            data['f1_score']
        ]
        values += values[:1]
        
        ax.plot(angles, values, 'o-', linewidth=2, label=name)
        ax.fill(angles, values, alpha=0.15)
    
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(metrics, fontsize=11)
    ax.set_ylim(0, 1)
    ax.set_title('Multi-Metric Performance Comparison', 
                 fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=10)
    ax.grid(True)
    
    plt.tight_layout()
    plt.savefig(MODEL_DIR / 'metrics_radar.png', dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {MODEL_DIR / 'metrics_radar.png'}")
    plt.close()

def plot_confusion_matrices(results, y_test):
    """Plot confusion matrices for all models"""
    
    n_models = len(results)
    fig, axes = plt.subplots(1, n_models, figsize=(6*n_models, 5))
    
    if n_models == 1:
        axes = [axes]
    
    states = ['fatigued', 'focused', 'stressed']
    
    for idx, (name, data) in enumerate(results.items()):
        cm = data['confusion_matrix']
        
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                   xticklabels=states, yticklabels=states,
                   ax=axes[idx], cbar_kws={'shrink': 0.8})
        
        axes[idx].set_title(f'{name}\nAccuracy: {data["accuracy"]:.3f}',
                           fontsize=12, fontweight='bold')
        axes[idx].set_ylabel('True Label', fontsize=10)
        axes[idx].set_xlabel('Predicted Label', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(MODEL_DIR / 'confusion_matrices.png', dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {MODEL_DIR / 'confusion_matrices.png'}")
    plt.close()

def generate_comparison_table(results):
    """Generate detailed comparison table"""
    
    # Literature benchmarks
    literature = {
        'Random Forest': {'acc': 0.784, 'f1': 0.76, 'source': 'Zhang et al. (2024)'},
        'SVM (RBF)': {'acc': 0.762, 'f1': 0.74, 'source': 'Zhang et al. (2024)'},
        'Logistic Regression': {'acc': 0.713, 'f1': 0.69, 'source': 'Zhang et al. (2024)'},
    }
    
    print("\n" + "="*80)
    print("COMPARISON WITH LITERATURE")
    print("="*80)
    print(f"{'Model':<25} {'Literature Acc':<15} {'Your Acc':<15} {'Difference':<15}")
    print("-"*80)
    
    for name in results.keys():
        your_acc = results[name]['accuracy']
        lit_acc = literature.get(name, {}).get('acc', 0)
        diff = your_acc - lit_acc
        diff_str = f"{diff:+.3f} ({diff/lit_acc*100:+.1f}%)" if lit_acc > 0 else "N/A"
        
        print(f"{name:<25} {lit_acc:<15.3f} {your_acc:<15.3f} {diff_str:<15}")
    
    print("="*80)
    
    print("\n" + "="*80)
    print("DETAILED METRICS - YOUR PROJECT")
    print("="*80)
    print(f"{'Model':<25} {'Accuracy':<12} {'Precision':<12} {'Recall':<12} {'F1-Score':<12}")
    print("-"*80)
    
    for name, data in results.items():
        print(f"{name:<25} {data['accuracy']:<12.4f} {data['precision']:<12.4f} "
              f"{data['recall']:<12.4f} {data['f1_score']:<12.4f}")
    
    print("="*80)

def main():
    """Run complete evaluation"""
    
    print("\n" + "="*80)
    print("PROJECT EVALUATION - Comparison with Literature")
    print("="*80)
    
    # Load data
    print("\n[1/5] Loading data...")
    X, y, feature_names = load_data()
    print(f"  Dataset: {X.shape[0]} samples, {X.shape[1]} features")
    print(f"  Classes: {np.unique(y)}")
    
    # Evaluate models
    print("\n[2/5] Training and evaluating models...")
    results, y_test = evaluate_models(X, y)
    
    # Generate comparison table
    print("\n[3/5] Generating comparison table...")
    generate_comparison_table(results)
    
    # Plot literature comparison
    print("\n[4/5] Creating visualizations...")
    plot_comparison_with_literature(results)
    plot_metrics_radar(results)
    plot_confusion_matrices(results, y_test)
    
    # Summary
    print("\n[5/5] Summary")
    print("="*80)
    best_model = max(results.keys(), key=lambda k: results[k]['accuracy'])
    print(f"✓ Best Model: {best_model}")
    print(f"✓ Accuracy: {results[best_model]['accuracy']:.4f}")
    print(f"✓ F1-Score: {results[best_model]['f1_score']:.4f}")
    print(f"✓ Visualizations saved to: {MODEL_DIR}")
    print("="*80 + "\n")

if __name__ == '__main__':
    main()