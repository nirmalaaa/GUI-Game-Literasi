# analyze_dataset.py
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

print("🔍 ANALYZING DATASET BIAS")
print("=" * 60)

# Load dataset
df = pd.read_csv("preprocessed_all.csv")
print(f"Dataset shape: {df.shape}")

# Check class distribution
if 'label' in df.columns:
    print("\n📊 CLASS DISTRIBUTION:")
    class_counts = df['label'].value_counts().sort_index()
    total = len(df)
    
    for label, count in class_counts.items():
        percentage = count / total * 100
        class_name = ["LEFT", "RIGHT", "UP"][label] if label in [0,1,2] else f"Class_{label}"
        print(f"  {class_name}: {count} samples ({percentage:.1f}%)")
    
    # Visualize
    plt.figure(figsize=(8, 5))
    colors = ['red', 'blue', 'green']
    class_names = ["LEFT", "RIGHT", "UP"] if len(class_counts) == 3 else [f"Class_{i}" for i in range(len(class_counts))]
    
    bars = plt.bar(class_names, class_counts.values, color=colors[:len(class_counts)])
    plt.title('Class Distribution in Dataset')
    plt.ylabel('Number of Samples')
    
    # Add count labels on bars
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + total*0.01,
                f'{int(height)}', ha='center', va='bottom')
    
    plt.tight_layout()
    plt.savefig('class_distribution.png', dpi=300)
    plt.show()
    print(f"\n✅ Saved class distribution plot")

# Check feature statistics for each class
if 'label' in df.columns and len(df.columns) > 1:
    print("\n📈 FEATURE STATISTICS PER CLASS:")
    
    # Select a few important features
    feature_cols = [col for col in df.columns if col != 'label']
    # Take first 3 features for analysis
    sample_features = feature_cols[:3] if len(feature_cols) >= 3 else feature_cols
    
    for label in sorted(df['label'].unique()):
        class_data = df[df['label'] == label]
        class_name = ["LEFT", "RIGHT", "UP"][label] if label in [0,1,2] else f"Class_{label}"
        
        print(f"\n{class_name} (n={len(class_data)}):")
        for feat in sample_features:
            mean_val = class_data[feat].mean()
            std_val = class_data[feat].std()
            print(f"  {feat}: mean={mean_val:.2f}, std={std_val:.2f}")

# Check if features are normalized
print("\n🔧 CHECKING FEATURE SCALES:")
feature_cols = [col for col in df.columns if col != 'label']
for feat in feature_cols[:5]:  # First 5 features
    min_val = df[feat].min()
    max_val = df[feat].max()
    mean_val = df[feat].mean()
    print(f"  {feat}: min={min_val:.2f}, max={max_val:.2f}, mean={mean_val:.2f}")

print("\n" + "=" * 60)
print("📋 RECOMMENDATIONS:")
print("1. If RIGHT class >> others → collect more LEFT/UP data")
print("2. If features not scaled → use StandardScaler")
print("3. If classes overlap → improve feature extraction")
print("=" * 60)