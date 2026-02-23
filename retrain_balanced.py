# retrain_fixed.py
import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.ensemble import VotingClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import matplotlib.pyplot as plt

print("⚖️ RETRAINING WITH PROPER LABEL HANDLING")
print("=" * 60)

# Load dataset
df = pd.read_csv("preprocessed_all.csv")
print(f"Dataset: {df.shape[0]} samples, {df.shape[1]} features")

# Check label type
print(f"\n🔍 Label column info:")
print(f"  Data type: {df['label'].dtype}")
print(f"  Unique values: {df['label'].unique()}")
print(f"  Sample values: {df['label'].iloc[:5].tolist()}")

# Convert string labels to numeric
le = LabelEncoder()
df['label_numeric'] = le.fit_transform(df['label'])

print(f"\n🔢 Label encoding mapping:")
for i, class_name in enumerate(le.classes_):
    count = (df['label_numeric'] == i).sum()
    print(f"  {class_name} → {i} ({count} samples)")

X = df.drop(["label", "label_numeric"], axis=1)
y = df["label_numeric"]

print(f"\n📊 Class distribution (numeric):")
class_counts = y.value_counts().sort_index()
for label_val, count in class_counts.items():
    class_name = le.inverse_transform([label_val])[0]
    percentage = count / len(y) * 100
    print(f"  {class_name} (class {label_val}): {count} samples ({percentage:.1f}%)")

# Calculate class weights for balancing
print(f"\n⚖️ Calculating class weights...")
total = len(y)
class_weights = {}
for label_val in class_counts.index:
    class_weights[label_val] = total / (len(class_counts) * class_counts[label_val])
    class_name = le.inverse_transform([label_val])[0]
    print(f"  {class_name}: weight = {class_weights[label_val]:.3f}")

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"\n🔀 Data split:")
print(f"  Training: {X_train.shape[0]} samples")
print(f"  Testing: {X_test.shape[0]} samples")

# Scale features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

print(f"\n📏 Feature scaling applied")

# Train Decision Tree WITH PROPER CLASS WEIGHTS
print("\n🌳 Training Decision Tree...")
dt = DecisionTreeClassifier(
    random_state=42,
    max_depth=6,
    min_samples_split=10,
    min_samples_leaf=5,
    class_weight=class_weights
)
dt.fit(X_train, y_train)

# Train KNN
print("📏 Training KNN...")
knn = KNeighborsClassifier(
    n_neighbors=5,
    weights='distance'
)
knn.fit(X_train_scaled, y_train)

# Train Ensemble
print("🤝 Training Ensemble...")
ensemble = VotingClassifier(
    estimators=[("dt", dt), ("knn", knn)],
    voting='soft'
)
ensemble.fit(X_train_scaled, y_train)

# Evaluate
print("\n📊 EVALUATION RESULTS:")
print("=" * 40)

# Test each model
for name, model, X_eval in [
    ("Decision Tree", dt, X_test),
    ("KNN", knn, X_test_scaled),
    ("Ensemble", ensemble, X_test_scaled)
]:
    y_pred = model.predict(X_eval)
    acc = accuracy_score(y_test, y_pred)
    
    print(f"\n{name}:")
    print(f"  Accuracy: {acc*100:.2f}%")
    
    # Confusion matrix
    cm = confusion_matrix(y_test, y_pred)
    class_names = le.classes_
    print(f"  Confusion Matrix:")
    print("     " + " ".join([f"{name:6s}" for name in class_names]))
    for i, row in enumerate(cm):
        row_str = f"{class_names[i]:5s} " + " ".join([f"{val:6d}" for val in row])
        print(f"  {row_str}")

# Detailed report
print("\n📋 DETAILED REPORT (Ensemble):")
y_pred_ensemble = ensemble.predict(X_test_scaled)
print(classification_report(y_test, y_pred_ensemble, 
                          target_names=le.classes_))

# Save models
print("\n💾 Saving models...")
joblib.dump(dt, "models/dt_fixed.pkl")
joblib.dump(knn, "models/knn_fixed.pkl")
joblib.dump(ensemble, "models/ensemble_fixed.pkl")
joblib.dump(scaler, "models/scaler_fixed.pkl")
joblib.dump(le, "models/label_encoder.pkl")  # Save label encoder!

print("✅ All models and encoder saved!")

# Test with sample data (using YOUR actual feature values)
print("\n🧪 TESTING WITH YOUR ACTUAL DATA:")
print("=" * 40)

# Your actual feature values from the log
test_cases = [
    # Format: [mean_x, std_x, mean_y, std_y, mean_z, std_z, mean_mag, std_mag, x_range, z_range]
    ([-216.3, 119.0, 193.9, 101.7, -972.6, 58.9, 1026.7, 65.3, 524.0, 236.0], "Your Sample 1"),
    ([-74.4, 108.1, 399.0, 196.4, -896.0, 209.6, 1017.0, 165.6, 436.0, 728.0], "Your Sample 2"),
    ([21.4, 196.2, 190.5, 131.5, -956.9, 62.8, 1004.4, 57.8, 560.0, 300.0], "Your Sample 3"),
]

print("\nPredictions for your recorded movements:")
for i, (features, description) in enumerate(test_cases):
    feat_array = np.array(features).reshape(1, -1)
    feat_scaled = scaler.transform(feat_array)
    
    pred_dt = dt.predict(feat_array)[0]
    pred_knn = knn.predict(feat_scaled)[0]
    pred_ensemble = ensemble.predict(feat_scaled)[0]
    
    # Get probabilities
    if hasattr(ensemble, 'predict_proba'):
        probs = ensemble.predict_proba(feat_scaled)[0]
        confidence = max(probs)
        prob_details = {le.classes_[i]: f"{p:.1%}" for i, p in enumerate(probs)}
    else:
        confidence = 0.8
        prob_details = {name: "N/A" for name in le.classes_}
    
    print(f"\n{description}:")
    print(f"  DT: {le.classes_[pred_dt]}, KNN: {le.classes_[pred_knn]}, Ensemble: {le.classes_[pred_ensemble]}")
    print(f"  Probabilities: {prob_details}")
    print(f"  Confidence: {confidence:.1%}")

print("\n" + "=" * 60)
print("✅ TRAINING COMPLETE!")
print("=" * 60)
print("\n📁 Models saved:")
print("  dt_fixed.pkl, knn_fixed.pkl, ensemble_fixed.pkl")
print("  scaler_fixed.pkl, label_encoder.pkl")
print("\n🎯 Next: Run detection with fixed models!")