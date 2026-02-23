# train_full.py
import pandas as pd
import numpy as np
import joblib
import os
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import cross_val_score
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.ensemble import VotingClassifier
from sklearn.metrics import accuracy_score, confusion_matrix

print("🤖 TRAINING FULL SYSTEM (Rule-based + ML)")
print("=" * 70)

# =====================================================
# 1. TRAIN SIMPLE RULE-BASED (ULTRA SIMPLE)
# =====================================================

files = []
for gesture in ["KIRI", "KANAN", "ATAS"]:
    filename = f"data_{gesture}.csv"
    if os.path.exists(filename):
        print(f"✓ Found: {filename}")
        files.append((gesture, filename))
    else:
        print(f"✗ Missing: {filename}")

if not files:
    print("\n❌ No training data for rule-based model!")
    exit()

all_data = []
all_labels = []

label_map = {"KIRI": 0, "KANAN": 1, "ATAS": 2}

print("\n📥 Loading gesture recordings...")

for gesture_name, filename in files:
    df = pd.read_csv(filename)
    sample_ids = df["sample_id"].unique()

    print(f"{gesture_name}: {len(sample_ids)} samples")

    for sample_id in sample_ids:
        sample_df = df[df["sample_id"] == sample_id]
        if len(sample_df) < 3:
            continue

        x_vals = sample_df["x"].values
        z_vals = sample_df["z"].values

        delta_x = x_vals[-1] - x_vals[0]
        delta_z = z_vals[-1] - z_vals[0]

        all_data.append([delta_x, delta_z])
        all_labels.append(label_map[gesture_name])

X = np.array(all_data)
y = np.array(all_labels)

print("\n📊 Rule-based Dataset Summary:")
print(f"Total samples: {len(X)}")
print(f" KIRI : {sum(y==0)}")
print(f" KANAN: {sum(y==1)}")
print(f" ATAS : {sum(y==2)}")

# Rule pattern calculation
patterns = {}
for gid in [0, 1, 2]:
    mask = y == gid
    if any(mask):
        gesture = ["KIRI", "KANAN", "ATAS"][gid]
        patterns[gesture] = (X[mask, 0].mean(), X[mask, 1].mean())

thresholds = {"left": -150, "right": 150, "up": 150}

model_info = {"patterns": patterns, "thresholds": thresholds}

os.makedirs("models", exist_ok=True)
joblib.dump(model_info, "models/simple_rules.pkl")

print("\n✅ Saved simple rule-based model → models/simple_rules.pkl")


# =====================================================
# 2. TRAIN MACHINE LEARNING MODELS (DT, KNN, ENSEMBLE)
# =====================================================

print("\n📘 Loading ML datasets (train_features.csv & test_features.csv)...")

train_df = pd.read_csv("train_features.csv")
test_df = pd.read_csv("test_features.csv")

X_train = train_df.drop("label", axis=1)
y_train = train_df["label"]

X_test = test_df.drop("label", axis=1)
y_test = test_df["label"]

# ============ Decision Tree ============
dt = DecisionTreeClassifier(random_state=42)
dt.fit(X_train, y_train)
y_pred_dt = dt.predict(X_test)

# ============ KNN (scaled, K=4) ============
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

knn = KNeighborsClassifier(n_neighbors=4)
knn.fit(X_train_scaled, y_train)
y_pred_knn = knn.predict(X_test_scaled)

# ============ Ensemble DT + KNN ============
ensemble = VotingClassifier(
    estimators=[("dt", dt), ("knn", knn)],
    voting="soft"
)
ensemble.fit(X_train_scaled, y_train)
y_pred_ensemble = ensemble.predict(X_test_scaled)


# =====================================================
# 3. SHOW ACCURACY
# =====================================================

acc_dt = accuracy_score(y_test, y_pred_dt)
acc_knn = accuracy_score(y_test, y_pred_knn)
acc_ens = accuracy_score(y_test, y_pred_ensemble)

print("\n🎯 ACCURACY RESULTS")
print("=" * 40)
print(f"Decision Tree     : {acc_dt*100:.2f}%")
print(f"KNN (K=4, scaled) : {acc_knn*100:.2f}%")
print(f"Ensemble (DT+KNN) : {acc_ens*100:.2f}%")

# Cross-validation
cv_dt = cross_val_score(dt, X_train, y_train, cv=5).mean()
cv_knn = cross_val_score(knn, X_train_scaled, y_train, cv=5).mean()
cv_ens = cross_val_score(ensemble, X_train_scaled, y_train, cv=5).mean()

print("\n📊 CROSS-VALIDATION")
print("=" * 40)
print(f"Decision Tree CV     : {cv_dt*100:.2f}%")
print(f"KNN CV               : {cv_knn*100:.2f}%")
print(f"Ensemble CV          : {cv_ens*100:.2f}%")


# =====================================================
# 4. CONFUSION MATRIX
# =====================================================

def plot_cm(y_true, y_pred, labels, title, filename):
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    plt.figure(figsize=(6,5))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
                xticklabels=labels, yticklabels=labels)
    plt.title(title)
    plt.xlabel("Predicted")
    plt.ylabel("Actual")
    plt.savefig(filename, dpi=300, bbox_inches="tight")
    plt.close()

plot_cm(y_test, y_pred_dt, [0,1,2], "Decision Tree", "models/cm_dt.png")
plot_cm(y_test, y_pred_knn, [0,1,2], "KNN", "models/cm_knn.png")
plot_cm(y_test, y_pred_ensemble, [0,1,2], "Ensemble", "models/cm_ensemble.png")

print("\n📁 Confusion matrices saved in models/:")
print("   - cm_dt.png")
print("   - cm_knn.png")
print("   - cm_ensemble.png")


# =====================================================
# 5. SAVE ALL MODELS
# =====================================================

joblib.dump(dt, "models/decision_tree_model.pkl")
joblib.dump(knn, "models/knn_model.pkl")
joblib.dump(ensemble, "models/ensemble_dt_knn.pkl")
joblib.dump(scaler, "models/scaler_knn.pkl")

print("\n🎉 TRAINING COMPLETE!")
print("All models saved in folder → models/")
print("=" * 70)
