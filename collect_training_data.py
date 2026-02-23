# collect_training_data.py
import serial
import numpy as np
import pandas as pd
import time
import re
import os

print("📱 COLLECT REAL TRAINING DATA")
print("=" * 50)

# Setup serial
ser = serial.Serial("COM7", 115200, timeout=0)
time.sleep(2)

data_collection = []
current_gesture = None
buffer = []

GESTURES = {
    "1": "KIRI",
    "2": "KANAN", 
    "3": "ATAS"
}

print("Kumpulkan data REAL dari gesture Anda!")
print("Ini akan meningkatkan akurasi signifikan.")
print("\nPanduan:")
print("1. Pilih gesture")
print("2. Tekan A di Microbit")
print("3. Lakukan gesture tersebut")
print("4. Tekan B di Microbit")
print("5. Ulangi 5-10x untuk setiap gesture")
print("=" * 50)

def save_to_csv(data, label, gesture_name):
    """Simpan data ke CSV"""
    filename = f"training_data_{gesture_name}.csv"
    
    # Buat dataframe
    df_data = []
    for i, sample in enumerate(data):
        row = [label, i] + sample
        df_data.append(row)
    
    # Columns
    cols = ['label', 'sample_idx', 'x', 'y', 'z']
    
    df = pd.DataFrame(df_data, columns=cols)
    
    # Save atau append
    if os.path.exists(filename):
        df.to_csv(filename, mode='a', header=False, index=False)
        print(f"  ✓ Ditambahkan ke {filename}")
    else:
        df.to_csv(filename, index=False)
        print(f"  ✓ Disimpan sebagai {filename}")
    
    return len(data)

try:
    while True:
        print("\n" + "="*50)
        print("PILIH GESTURE:")
        print("1. KIRI")
        print("2. KANAN")
        print("3. ATAS")
        print("S. Selesai & Train Model")
        print("="*50)
        
        choice = input("Pilihan (1/2/3/S): ").strip().upper()
        
        if choice == 'S':
            print("\n📊 Training model dengan data real...")
            break
        
        if choice not in GESTURES:
            print("Pilihan tidak valid!")
            continue
        
        gesture_name = GESTURES[choice]
        gesture_label = list(GESTURES.keys()).index(choice)  # 0, 1, 2
        
        print(f"\n🔵 Mengumpulkan data untuk: {gesture_name}")
        print(f"   Label: {gesture_label}")
        print("   Tekan A di Microbit untuk mulai...")
        
        # Reset
        buffer.clear()
        is_recording = False
        samples_collected = 0
        
        while True:
            if ser.in_waiting > 0:
                line = ser.readline().decode('ascii', errors='ignore').strip()
                
                if not line:
                    continue
                
                # START
                if line == "A" and not is_recording:
                    print(f"\n   🔴 REKAM {gesture_name} ke-{samples_collected + 1}...")
                    is_recording = True
                    buffer.clear()
                    continue
                
                # STOP
                elif line == "B" and is_recording:
                    is_recording = False
                    
                    if len(buffer) >= 10:
                        # Simpan semua data dalam buffer
                        for data_point in buffer:
                            data_collection.append({
                                'gesture': gesture_name,
                                'label': gesture_label,
                                'data': data_point
                            })
                        
                        samples_collected += 1
                        print(f"   ✓ Sample {samples_collected} terkumpul ({len(buffer)} data points)")
                        
                        # Tanya apakah lanjut
                        if samples_collected >= 5:
                            cont = input(f"   Lanjutkan {gesture_name}? (y/n): ").strip().lower()
                            if cont != 'y':
                                # Save to CSV
                                save_to_csv(
                                    [d['data'] for d in data_collection if d['gesture'] == gesture_name],
                                    gesture_label,
                                    gesture_name
                                )
                                data_collection = [d for d in data_collection if d['gesture'] != gesture_name]
                                break
                    else:
                        print("   ⚠️  Data terlalu sedikit!")
                    
                    print("   Tekan A untuk sample berikutnya...")
                    continue
                
                # DATA
                if is_recording:
                    nums = re.findall(r'-?\d+', line)
                    if len(nums) >= 3:
                        try:
                            x, y, z = int(nums[0]), int(nums[1]), int(nums[2])
                            if all(-2000 < v < 2000 for v in [x, y, z]):
                                buffer.append([x, y, z])
                                
                                count = len(buffer)
                                if count % 10 == 0:
                                    print(f"\r   📥 Data: {count:3d}", end='')
                        except:
                            pass
            
            time.sleep(0.001)

except KeyboardInterrupt:
    print("\n\n👋 Pengumpulan data dihentikan")

finally:
    ser.close()

# Jika ada data yang terkumpul, train model
if data_collection:
    print("\n🎯 Training model dengan data real...")
    
    # Implement training code here
    # (Gunakan kode training dari sebelumnya dengan data real)