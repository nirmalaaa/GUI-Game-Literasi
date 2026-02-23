# train_simple_effective.py
import numpy as np
import pandas as pd
import joblib
import os
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import StandardScaler

print("🤖 TRAIN SIMPLE BUT EFFECTIVE MODEL")
print("=" * 60)

# Cek file data
files_exist = []
for gesture in ["KIRI", "KANAN", "ATAS"]:
    filename = f"real_data_{gesture}.csv"
    if os.path.exists(filename):
        print(f"✓ Found: {filename}")
        files_exist.append(filename)
    else:
        print(f"✗ Missing: {filename}")

if len(files_exist) == 0:
    print("\n❌ No data found! Run collect_data_robust.py first.")
    exit()

# Load semua data
all_data = []
all_labels = []

for filename in files_exist:
    gesture_name = filename.replace("real_data_", "").replace(".csv", "")
    gesture_id = {"KIRI": 0, "KANAN": 1, "ATAS": 2}[gesture_name]
    
    print(f"\n📊 Loading {gesture_name}...")
    df = pd.read_csv(filename)
    
    # Process each sample
    sample_ids = df['sample_id'].unique()
    print(f"  Found {len(sample_ids)} samples")
    
    for sample_id in sample_ids:
        sample_df = df[df['sample_id'] == sample_id]
        
        if len(sample_df) < 8:  # Skip terlalu pendek
            continue
        
        x = sample_df['x'].values
        y = sample_df['y'].values
        z = sample_df['z'].values
        
        # HANYA 3 FITUR PENTING:
        # 1. Perubahan X (delta X) - untuk kiri/kanan
        # 2. Perubahan Z (delta Z) - untuk atas
        # 3. Rata-rata Z - untuk mengetahui posisi
        
        features = [
            x[-1] - x[0] if len(x) > 1 else 0,  # delta X
            z[-1] - z[0] if len(z) > 1 else 0,  # delta Z
            np.mean(z)                          # mean Z
        ]
        
        all_data.append(features)
        all_labels.append(gesture_id)

# Convert to arrays
X = np.array(all_data)
y = np.array(all_labels)

print(f"\n📈 Dataset Summary:")
print(f"Total samples: {len(X)}")
print(f"Features: {X.shape[1]} (simple features)")
print(f"Classes: {len(np.unique(y))}")

if len(X) < 10:
    print("❌ Not enough data! Need more samples.")
    exit()

# Split data (simple, no sklearn needed)
np.random.seed(42)
indices = np.arange(len(X))
np.random.shuffle(indices)

split_idx = int(0.8 * len(X))
train_idx = indices[:split_idx]
test_idx = indices[split_idx:]

X_train = X[train_idx]
y_train = y[train_idx]
X_test = X[test_idx]
y_test = y[test_idx]

print(f"Training: {len(X_train)} samples")
print(f"Testing: {len(X_test)} samples")

# Simple scaling
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Train SIMPLE Decision Tree
print("\n🌳 Training Decision Tree...")
model = DecisionTreeClassifier(
    max_depth=4,        # Simple tree
    min_samples_split=5,
    random_state=42
)
model.fit(X_train_scaled, y_train)

# Test
train_acc = model.score(X_train_scaled, y_train)
test_acc = model.score(X_test_scaled, y_test)

print(f"\n📊 Results:")
print(f"Training Accuracy: {train_acc:.2f}")
print(f"Testing Accuracy: {test_acc:.2f}")

# Test dengan data contoh
print("\n🧪 Test Examples:")
test_cases = [
    ([-300, 0, -1000], "KIRI - X negatif besar"),
    ([300, 0, -1000], "KANAN - X positif besar"),
    ([0, 300, -500], "ATAS - Z naik"),
    ([-50, 50, -800], "Netral - kecil"),
]

for features, desc in test_cases:
    features_scaled = scaler.transform([features])
    pred = model.predict(features_scaled)[0]
    prob = model.predict_proba(features_scaled)[0]
    
    gestures = ["KIRI", "KANAN", "ATAS"]
    print(f"{desc:20} → {gestures[pred]} (prob: {prob[pred]:.1%})")

# Save model
joblib.dump(model, "models/simple_dt.pkl")
joblib.dump(scaler, "models/simple_scaler.pkl")

print("\n" + "=" * 60)
print("✅ SIMPLE MODEL SAVED!")
print("=" * 60)
print("\nFeatures used (3 simple features):")
print("1. Delta X (perubahan X)")
print("2. Delta Z (perubahan Z)")
print("3. Mean Z (rata-rata Z)")
print("\nModels saved as simple_dt.pkl and simple_scaler.pkl")