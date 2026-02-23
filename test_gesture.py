import pandas as pd
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
import time
from sklearn.metrics import confusion_matrix, accuracy_score

# ===========================
# Load models + scaler
# ===========================
dt = joblib.load("models/decision_tree_model.pkl")
knn = joblib.load("models/knn_model.pkl")
ensemble = joblib.load("models/ensemble_dt_knn.pkl")
scaler = joblib.load("models/scaler_knn.pkl")

# ===========================
# Fungsi preprocessing CSV Microbit
# ===========================
def preprocess_microbit_csv(path):
    df = pd.read_csv(path)

    # Jika kolom x,y,z ada
    if all(col in df.columns for col in ['x','y','z']):
        X = df[['x','y','z']]

    # Jika export 1 kolom (misal "data.0;data.1;data.2;data.3")
    elif df.shape[1] == 1:
        df = df[df.columns[0]].astype(str).str.split(r'[;, \t]+', expand=True)
        if df.shape[1] >= 4:
            df.columns = ['timestamp','x','y','z'] + list(range(df.shape[1]-4))
        X = df[['x','y','z']]

    # Jika kolom lain (misal data.1, data.2,...)
    else:
        rename_map = {df.columns[i]: col for i,col in enumerate(['timestamp','x','y','z']) if i < df.shape[1]}
        df = df.rename(columns=rename_map)
        X = df[['x','y','z']]

    # Konversi numeric & drop NaN
    X = X.apply(pd.to_numeric, errors='coerce')
    X = X.dropna()

    # Scaling
    X_scaled = scaler.transform(X)
    return X_scaled

# ===========================
# Fungsi plot confusion matrix
# ===========================
def plot_conf_matrix(y_true, y_pred, labels, title="Confusion Matrix"):
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    plt.figure(figsize=(6,5))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=labels, yticklabels=labels)
    plt.xlabel("Predicted")
    plt.ylabel("Actual")
    plt.title(title)
    plt.show()

# ===========================
# Loop real-time prediksi
# ===========================
new_csv_path = "data/new_microbit.csv"  # ganti sesuai file Microbit baru
labels_csv_path = "data/new_microbit_labels.csv"  # opsional

# Load label asli kalau ada
try:
    true_labels = pd.read_csv(labels_csv_path)['label']
    evaluate = True
except:
    true_labels = None
    evaluate = False

print("⏳ Mulai loop prediksi real-time... Ctrl+C untuk berhenti")

while True:
    try:
        X_new = preprocess_microbit_csv(new_csv_path)

        # Prediksi
        y_pred_dt = dt.predict(X_new)
        y_pred_knn = knn.predict(X_new)
        y_pred_ensemble = ensemble.predict(X_new)

        print("\n--- Prediksi terbaru ---")
        print("Decision Tree:", y_pred_dt)
        print("KNN (K=4):", y_pred_knn)
        print("Ensemble:", y_pred_ensemble)

        # Evaluasi jika label asli ada
        if evaluate:
            acc_dt = accuracy_score(true_labels, y_pred_dt)
            acc_knn = accuracy_score(true_labels, y_pred_knn)
            acc_ensemble = accuracy_score(true_labels, y_pred_ensemble)

            print(f"DT Accuracy: {acc_dt*100:.2f}% | KNN Accuracy: {acc_knn*100:.2f}% | Ensemble Accuracy: {acc_ensemble*100:.2f}%")
            plot_conf_matrix(true_labels, y_pred_dt, labels=[0,1,2], title="DT Confusion Matrix")
            plot_conf_matrix(true_labels, y_pred_knn, labels=[0,1,2], title="KNN Confusion Matrix")
            plot_conf_matrix(true_labels, y_pred_ensemble, labels=[0,1,2], title="Ensemble Confusion Matrix")

        time.sleep(2)  # delay 2 detik, bisa disesuaikan

    except KeyboardInterrupt:
        print("\n⏹️ Loop dihentikan oleh user")
        break
    except Exception as e:
        print("⚠️ Error:", e)
        time.sleep(2)
