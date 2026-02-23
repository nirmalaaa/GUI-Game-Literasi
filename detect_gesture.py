import asyncio
import numpy as np
import joblib
from bleak import BleakClient
import warnings
import time

warnings.filterwarnings("ignore")

# Load models
try:
    ensemble = joblib.load("models_final_skripsi/ensemble.pkl")
    scaler = joblib.load("models_final_skripsi/scaler.pkl")
    le = joblib.load("models_final_skripsi/label_encoder.pkl")
    ML_AVAILABLE = True
except:
    ML_AVAILABLE = False

class GestureDetector:
    def __init__(self):
        self.buffer = []
        self.recording = False
        self.start_time = 0
        self.CHAR_UUID = "6e400002-b5a3-f393-e0a9-e50e24dcca9e"
        
        # ============================================
        # SETTING PENTING - GANTI DI SINI!
        # ============================================
        
        # MODE OPTIONS:
        # "handheld" = dipegang biasa (Y untuk kiri/kanan)
        # "wrist_v1" = di tangan versi 1 (X+ = kiri, X- = kanan)
        # "wrist_v2" = di tangan versi 2 (X- = kiri, X+ = kanan)
        
        self.FORCE_MODE = "handheld"  # <-- GANTI INI!
        
        # Thresholds (makin kecil = makin sensitif)
        self.thresholds = {
            'left': 25,
            'right': 20,
            'up': 30
        }
    
    async def run(self):
        """Main program"""
        address = "D8:A0:FA:21:8F:84"
        
        print("="*70)
        print("🎯 GESTURE DETECTION - STABLE & CONFIGURABLE")
        print("="*70)
        print(f"📱 CURRENT MODE: {self.FORCE_MODE.upper()}")
        print("="*70)
        print("\n💡 CARA GANTI MODE:")
        print("   Edit self.FORCE_MODE di __init__() jadi:")
        print("   • 'handheld' = dipegang biasa")
        print("   • 'wrist_v1' = jam tangan (X+ kiri, X- kanan)")
        print("   • 'wrist_v2' = jam tangan (X- kiri, X+ kanan)")
        print("="*70)
        
        print(f"\n🔗 Connecting to {address}...")
        
        try:
            async with BleakClient(address, timeout=10.0) as client:
                print("✅ Connected!")
                
                def handle_data(sender, data):
                    try:
                        text = data.decode('utf-8', errors='ignore').strip()
                        if not text:
                            return
                        
                        if len(text) == 1 and text in "AB":
                            if text == "A" and not self.recording:
                                self.recording = True
                                self.buffer = []
                                self.start_time = time.time()
                                print("\n" + "="*70)
                                print("🔴 RECORDING!")
                                print("-" * 70)
                            
                            elif text == "B" and self.recording:
                                self.recording = False
                                duration = time.time() - self.start_time
                                print(f"\n🟢 STOP! ({duration:.1f}s, {len(self.buffer)} samples)")
                                
                                if len(self.buffer) >= 8:
                                    self.classify_stable()
                                else:
                                    print(f"⚠️  Need min 8 samples")
                                
                                print("\n🔄 Press A for next gesture")
                            return
                        
                        if "," in text:
                            parts = text.split(",")
                            if len(parts) >= 3:
                                try:
                                    x = int(parts[0])
                                    y = int(parts[1])
                                    z = int(parts[2])
                                    
                                    if self.recording:
                                        self.buffer.append([x, y, z])
                                        if len(self.buffer) % 3 == 0:
                                            print(f"\r📥 {len(self.buffer):3d} | X={x:+5d} Y={y:+5d} Z={z:+5d}", end="", flush=True)
                                
                                except ValueError:
                                    pass
                    
                    except Exception as e:
                        print(f"\n⚠️ Error: {e}")
                
                await client.start_notify(self.CHAR_UUID, handle_data)
                
                print("\n" + "="*70)
                print("✅ READY!")
                print("="*70)
                print("📱 INSTRUCTIONS:")
                print("   1. Press A → start recording")
                print("   2. Move device (slow & clear)")
                print("   3. Press B → classify")
                print("="*70)
                print("\n📡 Waiting for input...\n")
                
                while True:
                    await asyncio.sleep(0.1)
        
        except KeyboardInterrupt:
            print("\n\n👋 Stopped")
        except Exception as e:
            print(f"\n❌ Error: {e}")
    
    def smooth_data(self, data):
        """Apply smoothing"""
        try:
            window = min(3, len(data) // 4)
            if window < 2:
                return data
            
            smoothed = np.copy(data).astype(float)
            for i in range(3):
                smoothed[:, i] = np.convolve(data[:, i], np.ones(window)/window, mode='same')
            return smoothed
        except:
            return data
    
    def classify_stable(self):
        """Stable classification with configurable mode"""
        print("\n" + "="*70)
        print("🧠 ANALYZING...")
        print("="*70)
        
        data = np.array(self.buffer)
        data = self.smooth_data(data)
        
        n = len(data)
        chunk = max(3, n // 3)
        
        # Calculate deltas
        dx = np.median(data[-chunk:, 0]) - np.median(data[:chunk, 0])
        dy = np.median(data[-chunk:, 1]) - np.median(data[:chunk, 1])
        dz = np.median(data[-chunk:, 2]) - np.median(data[:chunk, 2])
        
        # Ranges
        x_range = np.max(data[:, 0]) - np.min(data[:, 0])
        y_range = np.max(data[:, 1]) - np.min(data[:, 1])
        z_range = np.max(data[:, 2]) - np.min(data[:, 2])
        
        # Slopes
        indices = np.arange(n)
        x_slope = np.polyfit(indices, data[:, 0], 1)[0]
        y_slope = np.polyfit(indices, data[:, 1], 1)[0]
        z_slope = np.polyfit(indices, data[:, 2], 1)[0]
        
        print(f"\n📊 MEASUREMENTS:")
        print(f"   ΔX: {dx:+7.1f}  Range: {x_range:6.1f}  Slope: {x_slope:+6.2f}")
        print(f"   ΔY: {dy:+7.1f}  Range: {y_range:6.1f}  Slope: {y_slope:+6.2f}")
        print(f"   ΔZ: {dz:+7.1f}  Range: {z_range:6.1f}  Slope: {z_slope:+6.2f}")
        
        # Scoring based on mode
        scores = {'left': 0, 'right': 0, 'up': 0}
        
        mode = self.FORCE_MODE
        print(f"\n🎯 SCORING (Mode: {mode.upper()}):")
        
        # ==========================================
        # HANDHELD MODE
        # ==========================================
        if mode == "handheld":
            # LEFT = Y negative
            if dy < -self.thresholds['left']:
                scores['left'] += 40
                print(f"   LEFT: +40 (ΔY={dy:.1f})")
            if y_slope < -0.5:
                scores['left'] += 20
                print(f"   LEFT: +20 (slope)")
            if y_range > 30 and abs(dy) > abs(dz):
                scores['left'] += 20
                print(f"   LEFT: +20 (Y dominant)")
            if dy < -15:
                scores['left'] += 20
                print(f"   LEFT: +20 (direction)")
            
            # RIGHT = Y positive
            if dy > self.thresholds['right']:
                scores['right'] += 40
                print(f"   RIGHT: +40 (ΔY={dy:.1f})")
            if y_slope > 0.5:
                scores['right'] += 20
                print(f"   RIGHT: +20 (slope)")
            if y_range > 30 and abs(dy) > abs(dz):
                scores['right'] += 20
                print(f"   RIGHT: +20 (Y dominant)")
            if dy > 15:
                scores['right'] += 20
                print(f"   RIGHT: +20 (direction)")
            
            # Consistency
            if dy < 0 and y_slope < 0:
                scores['left'] += 10
                print(f"   LEFT: +10 (consistent)")
            if dy > 0 and y_slope > 0:
                scores['right'] += 10
                print(f"   RIGHT: +10 (consistent)")
        
        # ==========================================
        # WRIST V1: X positive = LEFT
        # ==========================================
        elif mode == "wrist_v1":
            # LEFT = X positive
            if dx > self.thresholds['left']:
                scores['left'] += 40
                print(f"   LEFT: +40 (ΔX={dx:.1f})")
            if x_slope > 0.5:
                scores['left'] += 20
                print(f"   LEFT: +20 (slope)")
            if x_range > 30 and abs(dx) > abs(dz):
                scores['left'] += 20
                print(f"   LEFT: +20 (X dominant)")
            if dx > 15:
                scores['left'] += 20
                print(f"   LEFT: +20 (direction)")
            
            # RIGHT = X negative
            if dx < -self.thresholds['right']:
                scores['right'] += 40
                print(f"   RIGHT: +40 (ΔX={dx:.1f})")
            if x_slope < -0.5:
                scores['right'] += 20
                print(f"   RIGHT: +20 (slope)")
            if x_range > 30 and abs(dx) > abs(dz):
                scores['right'] += 20
                print(f"   RIGHT: +20 (X dominant)")
            if dx < -15:
                scores['right'] += 20
                print(f"   RIGHT: +20 (direction)")
            
            # Consistency
            if dx > 0 and x_slope > 0:
                scores['left'] += 10
                print(f"   LEFT: +10 (consistent)")
            if dx < 0 and x_slope < 0:
                scores['right'] += 10
                print(f"   RIGHT: +10 (consistent)")
        
        # ==========================================
        # WRIST V2: X negative = LEFT
        # ==========================================
        elif mode == "wrist_v2":
            # LEFT = X negative
            if dx < -self.thresholds['left']:
                scores['left'] += 40
                print(f"   LEFT: +40 (ΔX={dx:.1f})")
            if x_slope < -0.5:
                scores['left'] += 20
                print(f"   LEFT: +20 (slope)")
            if x_range > 30 and abs(dx) > abs(dz):
                scores['left'] += 20
                print(f"   LEFT: +20 (X dominant)")
            if dx < -15:
                scores['left'] += 20
                print(f"   LEFT: +20 (direction)")
            
            # RIGHT = X positive
            if dx > self.thresholds['right']:
                scores['right'] += 40
                print(f"   RIGHT: +40 (ΔX={dx:.1f})")
            if x_slope > 0.5:
                scores['right'] += 20
                print(f"   RIGHT: +20 (slope)")
            if x_range > 30 and abs(dx) > abs(dz):
                scores['right'] += 20
                print(f"   RIGHT: +20 (X dominant)")
            if dx > 15:
                scores['right'] += 20
                print(f"   RIGHT: +20 (direction)")
            
            # Consistency
            if dx < 0 and x_slope < 0:
                scores['left'] += 10
                print(f"   LEFT: +10 (consistent)")
            if dx > 0 and x_slope > 0:
                scores['right'] += 10
                print(f"   RIGHT: +10 (consistent)")
        
        # ==========================================
        # UP (same for all modes)
        # ==========================================
        if dz > self.thresholds['up']:
            scores['up'] += 40
            print(f"   UP: +40 (ΔZ={dz:.1f})")
        if z_slope > 0.8:
            scores['up'] += 20
            print(f"   UP: +20 (slope)")
        if z_range > 40:
            scores['up'] += 20
            print(f"   UP: +20 (Z active)")
        if dz > 20:
            scores['up'] += 20
            print(f"   UP: +20 (direction)")
        if dz > 0 and z_slope > 0:
            scores['up'] += 10
            print(f"   UP: +10 (consistent)")
        
        # ==========================================
        # FINAL DECISION
        # ==========================================
        print(f"\n📊 FINAL SCORES:")
        for gesture, score in sorted(scores.items(), key=lambda x: x[1], reverse=True):
            bar = "█" * (score // 5)
            print(f"   {gesture.upper():>5s}: {bar} {score}")
        
        winner = max(scores, key=scores.get)
        win_score = scores[winner]
        
        if win_score < 40:
            final = "unknown"
            print(f"\n⚠️  Score too low ({win_score}), movement unclear")
        else:
            final = winner
        
        print("\n" + "="*70)
        
        if final == "left":
            print("🎯 RESULT: 👈 LEFT")
        elif final == "right":
            print("🎯 RESULT: 👉 RIGHT")
        elif final == "up":
            print("🎯 RESULT: 👆 UP")
        else:
            print("🎯 RESULT: ❓ UNCLEAR")
        
        print("="*70)
        
        return final

def main():
    print("\n🚀 Starting Stable Gesture Detection...")
    print("\n⚙️  CONFIGURATION:")
    print("   Edit self.FORCE_MODE in __init__() to change mode")
    print("   Options: 'handheld', 'wrist_v1', 'wrist_v2'")
    print("   Test each mode to find which works best!\n")
    
    detector = GestureDetector()
    asyncio.run(detector.run())

if __name__ == "__main__":
    main()