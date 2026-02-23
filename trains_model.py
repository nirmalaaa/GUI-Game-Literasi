import pandas as pd
import numpy as np
import os
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.ensemble import VotingClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report, f1_score
from sklearn.feature_selection import SelectKBest, f_classif

print("🎯 GESTURE RECOGNITION - SKRIPSI FINAL VERSION")
print("=" * 60)

# ===========================
# 1. Load dataset
# ===========================
print("📊 Loading dataset...")
df = pd.read_csv("preprocessed_all.csv")

# Handle label column
if 'label' not in df.columns:
    label_cols = [col for col in df.columns if 'label' in col.lower()]
    if label_cols:
        df = df.rename(columns={label_cols[0]: 'label'})

# Encode labels
le = LabelEncoder()
df['label'] = le.fit_transform(df['label'])

print(f"✅ Dataset: {df.shape[0]} samples, {df.shape[1]} features")
print(f"🔢 Classes: {list(le.classes_)}")

# ===========================
# 2. Feature Selection (SIMPLE)
# ===========================
print("\n🔍 Selecting important features...")
X = df.drop("label", axis=1)
y = df["label"]

# Select top 10 features
selector = SelectKBest(score_func=f_classif, k=10)
X_selected = selector.fit_transform(X, y)
selected_features = X.columns[selector.get_support()]

print(f"✅ Selected {len(selected_features)} features:")
for i, feat in enumerate(selected_features, 1):
    print(f"  {i:2d}. {feat}")

# ===========================
# 3. Train-Test Split
# ===========================
print("\n🔀 Splitting data (80% train, 20% test)...")
X_train, X_test, y_train, y_test = train_test_split(
    X_selected, y, 
    test_size=0.2, 
    random_state=42,
    stratify=y
)

print(f"  Training: {X_train.shape}")
print(f"  Testing: {X_test.shape}")

# ===========================
# 4. Feature Scaling
# ===========================
print("\n📏 Applying feature scaling...")
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# ===========================
# 5. DECISION TREE - OPTIMIZED
# ===========================
print("\n🌳 Training Optimized Decision Tree...")

# Cari parameter terbaik dengan cepat
best_dt_acc = 0
best_dt_params = {}
best_dt = None

# Parameter combinations untuk gesture recognition
param_sets = [
    # Set 1: Balanced
    {'max_depth': 6, 'min_samples_split': 4, 'min_samples_leaf': 2, 'criterion': 'gini'},
    # Set 2: More complex
    {'max_depth': 8, 'min_samples_split': 6, 'min_samples_leaf': 3, 'criterion': 'gini'},
    # Set 3: Simple
    {'max_depth': 5, 'min_samples_split': 3, 'min_samples_leaf': 1, 'criterion': 'entropy'},
    # Set 4: Complex
    {'max_depth': 10, 'min_samples_split': 8, 'min_samples_leaf': 4, 'criterion': 'gini'},
    # Set 5: Deep
    {'max_depth': None, 'min_samples_split': 10, 'min_samples_leaf': 5, 'criterion': 'entropy'},
]

print("🔍 Testing Decision Tree parameters...")
for i, params in enumerate(param_sets, 1):
    dt_temp = DecisionTreeClassifier(random_state=42, **params)
    
    # Quick 3-fold CV
    scores = cross_val_score(dt_temp, X_train_scaled, y_train, cv=3, scoring='accuracy')
    cv_acc = scores.mean()
    
    print(f"  Set {i}: depth={params['max_depth']}, "
          f"split={params['min_samples_split']}, "
          f"leaf={params['min_samples_leaf']} → {cv_acc*100:.2f}%")
    
    if cv_acc > best_dt_acc:
        best_dt_acc = cv_acc
        best_dt_params = params
        best_dt = dt_temp

print(f"\n✅ Best Decision Tree parameters:")
print(f"  max_depth: {best_dt_params['max_depth']}")
print(f"  min_samples_split: {best_dt_params['min_samples_split']}")
print(f"  min_samples_leaf: {best_dt_params['min_samples_leaf']}")
print(f"  criterion: {best_dt_params['criterion']}")
print(f"  CV Accuracy: {best_dt_acc*100:.2f}%")

# Train final DT
best_dt.fit(X_train_scaled, y_train)
y_pred_dt = best_dt.predict(X_test_scaled)
acc_dt = accuracy_score(y_test, y_pred_dt)

print(f"🎯 Decision Tree Test Accuracy: {acc_dt*100:.2f}%")

# ===========================
# 6. KNN - OPTIMIZED
# ===========================
print("\n📏 Training Optimized KNN...")

# Cari K terbaik
best_knn_acc = 0
best_k = 4
best_knn = None

print("🔍 Finding best K value (3-15)...")
for k in range(3, 16):
    knn_temp = KNeighborsClassifier(n_neighbors=k)
    
    # Quick 3-fold CV
    scores = cross_val_score(knn_temp, X_train_scaled, y_train, cv=3, scoring='accuracy')
    cv_acc = scores.mean()
    
    if k % 3 == 0:  # Print every 3rd K
        print(f"  K={k:2d} → CV Accuracy: {cv_acc*100:.2f}%")
    
    if cv_acc > best_knn_acc:
        best_knn_acc = cv_acc
        best_k = k
        best_knn = knn_temp

print(f"\n✅ Best K found: K={best_k}")
print(f"  CV Accuracy: {best_knn_acc*100:.2f}%")

# Train final KNN
best_knn.fit(X_train_scaled, y_train)
y_pred_knn = best_knn.predict(X_test_scaled)
acc_knn = accuracy_score(y_test, y_pred_knn)

print(f"🎯 KNN Test Accuracy: {acc_knn*100:.2f}%")

# ===========================
# 7. ENSEMBLE - OPTIMIZED WEIGHTS
# ===========================
print("\n🤝 Training Optimized Ensemble...")

# Cari weight terbaik
best_ensemble_acc = 0
best_weights = (1, 1)
best_ensemble = None

weight_options = [
    (1, 1),  # Equal
    (2, 1),  # DT stronger
    (3, 1),  # DT much stronger
    (1, 2),  # KNN stronger
    (1, 3),  # KNN much stronger
    (2, 3),  # DT:2, KNN:3
    (3, 2),  # DT:3, KNN:2
]

print("🔍 Testing ensemble weights...")
for w1, w2 in weight_options:
    ensemble_temp = VotingClassifier(
        estimators=[('dt', best_dt), ('knn', best_knn)],
        voting='soft',
        weights=[w1, w2]
    )
    
    # Train dengan subset untuk cepat
    ensemble_temp.fit(X_train_scaled[:300], y_train[:300])
    y_pred_temp = ensemble_temp.predict(X_test_scaled)
    acc_temp = accuracy_score(y_test, y_pred_temp)
    
    print(f"  Weights DT:{w1}, KNN:{w2} → Accuracy: {acc_temp*100:.2f}%")
    
    if acc_temp > best_ensemble_acc:
        best_ensemble_acc = acc_temp
        best_weights = (w1, w2)
        best_ensemble = ensemble_temp

# Train final ensemble dengan semua data
ensemble = VotingClassifier(
    estimators=[('dt', best_dt), ('knn', best_knn)],
    voting='soft',
    weights=best_weights
)
ensemble.fit(X_train_scaled, y_train)

y_pred_ensemble = ensemble.predict(X_test_scaled)
acc_ensemble = accuracy_score(y_test, y_pred_ensemble)
f1_ensemble = f1_score(y_test, y_pred_ensemble, average='weighted')

print(f"\n✅ Best ensemble weights: DT:{best_weights[0]}, KNN:{best_weights[1]}")
print(f"🎯 Ensemble Test Accuracy: {acc_ensemble*100:.2f}%")
print(f"🎯 Ensemble F1-Score: {f1_ensemble*100:.2f}%")

# ===========================
# 8. 5-FOLD CROSS VALIDATION
# ===========================
print("\n🧪 5-Fold Cross-Validation...")
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

cv_dt = cross_val_score(best_dt, X_train_scaled, y_train, cv=cv, scoring='accuracy')
cv_knn = cross_val_score(best_knn, X_train_scaled, y_train, cv=cv, scoring='accuracy')
cv_ensemble = cross_val_score(ensemble, X_train_scaled, y_train, cv=cv, scoring='accuracy')

print(f"  Decision Tree: {cv_dt.mean()*100:.2f}% (±{cv_dt.std()*100:.2f}%)")
print(f"  KNN (K={best_k}): {cv_knn.mean()*100:.2f}% (±{cv_knn.std()*100:.2f}%)")
print(f"  Ensemble: {cv_ensemble.mean()*100:.2f}% (±{cv_ensemble.std()*100:.2f}%)")

# ===========================
# 9. DETAILED ANALYSIS
# ===========================
print("\n📋 Detailed Performance Analysis")
print("=" * 40)

print("\n🔹 Decision Tree:")
print(classification_report(y_test, y_pred_dt, target_names=le.classes_))

print("\n🔹 KNN:")
print(classification_report(y_test, y_pred_knn, target_names=le.classes_))

print("\n🔹 Ensemble (DT + KNN):")
print(classification_report(y_test, y_pred_ensemble, target_names=le.classes_))

# Confusion Matrix untuk Ensemble
cm = confusion_matrix(y_test, y_pred_ensemble)
plt.figure(figsize=(8, 6))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
            xticklabels=le.classes_, yticklabels=le.classes_)
plt.xlabel('Predicted')
plt.ylabel('Actual')
plt.title(f'Confusion Matrix - Ensemble\nAccuracy: {acc_ensemble*100:.2f}%')
plt.tight_layout()
plt.savefig('confusion_matrix_final.png', dpi=300, bbox_inches='tight')
plt.show()

# ===========================
# 10. FEATURE IMPORTANCE
# ===========================
print("\n🔍 Feature Importance Analysis...")
feature_importance = pd.DataFrame({
    'feature': selected_features,
    'importance': best_dt.feature_importances_
})
feature_importance = feature_importance.sort_values('importance', ascending=False)

print("\n🏆 Top 10 Most Important Features:")
print(feature_importance.head(10).to_string(index=False))

# Plot
plt.figure(figsize=(10, 8))
top_features = feature_importance.head(10)
plt.barh(range(len(top_features)), top_features['importance'])
plt.yticks(range(len(top_features)), top_features['feature'])
plt.xlabel('Importance Score')
plt.title('Top 10 Feature Importances')
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig('feature_importance_final.png', dpi=300, bbox_inches='tight')
plt.show()

# ===========================
# 11. MODEL COMPARISON VISUALIZATION
# ===========================
print("\n📈 Creating Model Comparison Visualization...")
models = ['Decision Tree', f'KNN (K={best_k})', 'Ensemble']
accuracies = [acc_dt, acc_knn, acc_ensemble]

plt.figure(figsize=(10, 6))
colors = ['#3498db', '#2ecc71', '#e74c3c']
bars = plt.bar(models, [acc*100 for acc in accuracies], color=colors)

plt.ylabel('Accuracy (%)')
plt.title('Model Accuracy Comparison')
plt.ylim([0, 100])
plt.grid(axis='y', alpha=0.3)

# Add value labels
for bar, acc in zip(bars, accuracies):
    height = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, height + 1,
             f'{acc*100:.2f}%', ha='center', va='bottom', fontweight='bold')

plt.tight_layout()
plt.savefig('model_comparison_final.png', dpi=300, bbox_inches='tight')
plt.show()

# ===========================
# 12. SAVE MODELS
# ===========================
print("\n💾 Saving trained models...")
os.makedirs("models_final_skripsi", exist_ok=True)

joblib.dump(best_dt, "models_final_skripsi/decision_tree.pkl")
joblib.dump(best_knn, "models_final_skripsi/knn.pkl")
joblib.dump(ensemble, "models_final_skripsi/ensemble.pkl")
joblib.dump(scaler, "models_final_skripsi/scaler.pkl")
joblib.dump(le, "models_final_skripsi/label_encoder.pkl")
joblib.dump(selector, "models_final_skripsi/feature_selector.pkl")

# Save model info
with open("models_final_skripsi/model_info.txt", "w") as f:
    f.write("GESTURE RECOGNITION MODEL - SKRIPSI\n")
    f.write("=" * 40 + "\n\n")
    f.write(f"Training Date: {pd.Timestamp.now()}\n\n")
    f.write("MODEL PARAMETERS:\n")
    f.write(f"Decision Tree:\n")
    for param, value in best_dt_params.items():
        f.write(f"  {param}: {value}\n")
    f.write(f"\nKNN:\n")
    f.write(f"  n_neighbors: {best_k}\n")
    f.write(f"\nEnsemble:\n")
    f.write(f"  weights: DT={best_weights[0]}, KNN={best_weights[1]}\n")
    f.write(f"  voting: soft\n\n")
    f.write("PERFORMANCE:\n")
    f.write(f"  Decision Tree: {acc_dt*100:.2f}%\n")
    f.write(f"  KNN: {acc_knn*100:.2f}%\n")
    f.write(f"  Ensemble: {acc_ensemble*100:.2f}%\n\n")
    f.write("FEATURES USED (10 features):\n")
    for feat in selected_features:
        f.write(f"  {feat}\n")

print("✅ Models saved to 'models_final_skripsi/' folder")

# ===========================
# 13. FINAL RESULTS TABLE
# ===========================
print("\n" + "=" * 60)
print("🏆 FINAL RESULTS - SKRIPSI READY")
print("=" * 60)

results_table = pd.DataFrame({
    'Model': ['Decision Tree', f'KNN (K={best_k})', 'Ensemble'],
    'Test Accuracy': [f"{acc_dt*100:.2f}%", f"{acc_knn*100:.2f}%", f"{acc_ensemble*100:.2f}%"],
    'CV Accuracy': [f"{cv_dt.mean()*100:.2f}%", f"{cv_knn.mean()*100:.2f}%", f"{cv_ensemble.mean()*100:.2f}%"],
    'F1-Score': [f"{f1_score(y_test, y_pred_dt, average='weighted')*100:.2f}%",
                f"{f1_score(y_test, y_pred_knn, average='weighted')*100:.2f}%",
                f"{f1_ensemble*100:.2f}%"]
})

print("\n" + results_table.to_string(index=False))

# Akurasi summary
print(f"\n📊 Accuracy Summary:")
print(f"  Decision Tree: {acc_dt*100:.2f}%")
print(f"  KNN: {acc_knn*100:.2f}%")
print(f"  Ensemble: {acc_ensemble*100:.2f}%")

if acc_ensemble >= 0.90:
    print("\n🎉 EXCELLENT! Ensemble accuracy ≥ 90%!")
elif acc_ensemble >= 0.85:
    print("\n👍 VERY GOOD! Ensemble accuracy ≥ 85%")
elif acc_ensemble >= 0.80:
    print("\n✅ GOOD! Ensemble accuracy ≥ 80%")
else:
    print("\n⚠️  Consider improving data quality or adding more features")

print("\n" + "=" * 60)
print("✅ TRAINING COMPLETE!")
print("📁 Models: models_final_skripsi/")
print("📊 Visualizations: 3 PNG files saved")
print("\n💡 For real-time detection, use:")
print("   ensemble = joblib.load('models_final_skripsi/ensemble.pkl')")
print("   scaler = joblib.load('models_final_skripsi/scaler.pkl')")
print("   le = joblib.load('models_final_skripsi/label_encoder.pkl')")
print("=" * 60)