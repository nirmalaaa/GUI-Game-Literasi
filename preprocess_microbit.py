import pandas as pd
import numpy as np
import glob
from scipy.signal import butter, filtfilt
from scipy import stats
from sklearn.preprocessing import StandardScaler
import os

DATA_PATH = "data/raw/"
GESTURES = ["left", "right", "up"]
OUTPUT_FILE = "features_for_model.csv"

# ===========================
# Fungsi bantu
# ===========================
def load_microbit_csv(path):
    # coba delimiter umum Microbit
    for sep in [",", ";", "\t"]:
        try:
            df = pd.read_csv(path, sep=sep, engine="python")
            if df.shape[1] >= 4:
                return df
        except:
            pass
    # jika masih 1 kolom → split manual
    try:
        df = pd.read_csv(path, header=None, names=["raw"])
        df = df["raw"].str.split(r'[;, \t]+', expand=True)
        return df
    except:
        return None

def lowpass_filter(data, cutoff=3, fs=50, order=4):
    nyq = 0.5 * fs
    normal = cutoff / nyq
    b, a = butter(order, normal, btype='low')
    return filtfilt(b, a, data)

def extract_features(df):
    features = {}

    # Kolom akselerometer sudah filtered
    for col in ["x_f","y_f","z_f"]:
        vals = df[col].values
        features[f"{col}_mean"] = np.mean(vals)
        features[f"{col}_std"] = np.std(vals)
        features[f"{col}_min"] = np.min(vals)
        features[f"{col}_max"] = np.max(vals)
        features[f"{col}_median"] = np.median(vals)
        features[f"{col}_mad"] = np.mean(np.abs(vals - np.mean(vals)))
        features[f"{col}_energy"] = np.sum(vals**2)/len(vals)

    # Magnitude vector
    mag = np.sqrt(df["x_f"]**2 + df["y_f"]**2 + df["z_f"]**2)
    features["mag_mean"] = np.mean(mag)
    features["mag_std"] = np.std(mag)
    features["mag_min"] = np.min(mag)
    features["mag_max"] = np.max(mag)

    return features

def process_file(path, label):
    df = load_microbit_csv(path)
    if df is None or df.shape[1] < 4:
        print(f"❌ Gagal parsing: {path}")
        return None

    df = df.iloc[:, :4]
    df.columns = ["timestamp","x","y","z"]

    # Numeric
    for c in ["x","y","z"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna()
    df = df.drop_duplicates(subset="timestamp")

    # Optional: hapus outlier z-score ±3
    df = df[(np.abs(stats.zscore(df[["x","y","z"]])) < 3).all(axis=1)]

    # Filter
    df["x_f"] = lowpass_filter(df["x"])
    df["y_f"] = lowpass_filter(df["y"])
    df["z_f"] = lowpass_filter(df["z"])

    # Feature extraction
    feats = extract_features(df)
    feats["label"] = label
    return feats

# ===========================
# Main pipeline
# ===========================
all_features = []

for gesture in GESTURES:
    files = glob.glob(os.path.join(DATA_PATH, f"microbit-data-{gesture}*.csv"))
    print(f"\n📂 Gesture {gesture}: {len(files)} file")
    for f in files:
        feat = process_file(f, gesture)
        if feat:
            all_features.append(feat)

if len(all_features) == 0:
    raise ValueError("❌ Tidak ada file berhasil diproses!")

# Convert ke DataFrame
df_features = pd.DataFrame(all_features)

# Opsional: scaling untuk SVM/KNN/NN
# scaler = StandardScaler()
# df_scaled = df_features.copy()
# cols = df_features.columns.drop("label")
# df_scaled[cols] = scaler.fit_transform(df_features[cols])
# df_features = df_scaled

df_features.to_csv(OUTPUT_FILE, index=False)
print(f"\n✅ Preprocessing & feature extraction selesai!")
print(f"➡️ Saved: {OUTPUT_FILE}")
