# collect_simple.py
import serial
import numpy as np
import pandas as pd
import time
import re
import os

print("📱 SIMPLE DATA COLLECTION")
print("=" * 60)

# Setup serial langsung tanpa fungsi connect
ser = None
try:
    ser = serial.Serial("COM7", 115200, timeout=0.1)
    time.sleep(2)
    ser.reset_input_buffer()
    print("✅ Connected to COM7")
except Exception as e:
    print(f"❌ Failed to connect: {e}")
    print("1. Check microbit is connected")
    print("2. Check COM port is correct")
    print("3. Make sure microbit program is loaded")
    exit()

GESTURES = {"KIRI": 0, "KANAN": 1, "ATAS": 2}

print("\n📋 INSTRUKSI:")
print("=" * 60)
print("Untuk setiap gesture, kumpulkan 5 samples:")
print("1. Tekan A di Microbit untuk mulai")
print("2. Lakukan gesture dengan JELAS")
print("3. Tekan B di Microbit untuk stop")
print("=" * 60)
print("\n💡 Pastikan gerakan TEGAS dan BERBEDA!")

def collect_sample(gesture_name):
    """Kumpulkan satu sample"""
    print(f"\n🔵 Sample untuk: {gesture_name}")
    print("Tunggu tombol A...")
    
    buffer = []
    recording = False
    
    while True:
        try:
            if ser.in_waiting > 0:
                line = ser.readline().decode('ascii', errors='ignore').strip()
                
                if not line:
                    continue
                
                # START
                if line == "A" and not recording:
                    print(f"🔴 Recording {gesture_name}...")
                    recording = True
                    buffer.clear()
                    continue
                
                # STOP
                elif line == "B" and recording:
                    recording = False
                    
                    if len(buffer) >= 5:
                        print(f"✓ Collected {len(buffer)} data points")
                        
                        # Show summary
                        if buffer:
                            first = buffer[0]
                            last = buffer[-1]
                            delta_x = last[0] - first[0]
                            delta_z = last[2] - first[2]
                            
                            print(f"  ΔX: {delta_x:6d} (X: {first[0]:5d} → {last[0]:5d})")
                            print(f"  ΔZ: {delta_z:6d} (Z: {first[2]:5d} → {last[2]:5d})")
                            
                            # Simple validation
                            if gesture_name == "KIRI" and delta_x > -50:
                                print("  ⚠️  Warning: Should move LEFT more (negative ΔX)")
                            elif gesture_name == "KANAN" and delta_x < 50:
                                print("  ⚠️  Warning: Should move RIGHT more (positive ΔX)")
                            elif gesture_name == "ATAS" and delta_z < 50:
                                print("  ⚠️  Warning: Should lift UP more (positive ΔZ)")
                        
                        return buffer
                    else:
                        print("⚠️  Too little data! Try again.")
                        return None
                
                # DATA
                if recording:
                    nums = re.findall(r'-?\d+', line)
                    if len(nums) >= 3:
                        try:
                            x, y, z = map(int, nums[:3])
                            if -2000 < x < 2000 and -2000 < y < 2000 and -2000 < z < 2000:
                                buffer.append([x, y, z])
                                print(f"\r📥 Data: {len(buffer):3d}", end='')
                        except:
                            pass
        
        except Exception as e:
            print(f"\n⚠️  Error: {e}")
            break
        
        time.sleep(0.01)
    
    return None

try:
    for gesture in ["KIRI", "KANAN", "ATAS"]:
        print(f"\n{'='*60}")
        print(f"COLLECTING: {gesture}")
        print(f"{'='*60}")
        
        samples = []
        sample_count = 0
        
        while sample_count < 5:
            print(f"\n📝 Sample {sample_count + 1}/5")
            sample_data = collect_sample(gesture)
            
            if sample_data:
                samples.append(sample_data)
                sample_count += 1
                print(f"✓ Sample {sample_count} saved")
            else:
                print("✗ Sample failed, retrying")
            
            if sample_count < 5:
                print("\n⏸️  Wait 3 seconds...")
                time.sleep(3)
        
        # Save to CSV
        filename = f"data_{gesture}.csv"
        all_rows = []
        
        for i, sample_data in enumerate(samples):
            for j, point in enumerate(sample_data):
                row = [GESTURES[gesture], i, j] + point
                all_rows.append(row)
        
        df = pd.DataFrame(all_rows, columns=['label', 'sample_id', 'timestep', 'x', 'y', 'z'])
        
        if os.path.exists(filename):
            df.to_csv(filename, mode='a', header=False, index=False)
            print(f"  ✓ Appended to {filename}")
        else:
            df.to_csv(filename, index=False)
            print(f"  ✓ Saved as {filename}")
        
        print(f"\n✅ Finished {gesture}: {len(samples)} samples")
        
        if gesture != "ATAS":
            print("\n⏸️  Pause 5 seconds before next gesture...")
            time.sleep(5)

    print(f"\n{'='*60}")
    print("🎉 DATA COLLECTION COMPLETE!")
    print(f"{'='*60}")
    
    # Summary
    for gesture in GESTURES:
        filename = f"data_{gesture}.csv"
        if os.path.exists(filename):
            df = pd.read_csv(filename)
            samples = df['sample_id'].nunique()
            print(f"{gesture}: {samples} samples")

except KeyboardInterrupt:
    print("\n\n⚠️  Stopped by user")

except Exception as e:
    print(f"\n❌ Error: {e}")

finally:
    if ser and ser.is_open:
        ser.close()
        print("✅ Serial port closed")