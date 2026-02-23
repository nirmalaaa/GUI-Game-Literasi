import asyncio
from bleak import BleakClient
import numpy as np
import warnings
import threading
import time
import queue

warnings.filterwarnings("ignore")

# ============================================
# FIXED LEFT/RIGHT DETECTION - ROOT CAUSE FIX
# ============================================

class GestureState:
    def __init__(self):
        self.latest_gesture = None
        self.is_connected = False
        self.is_recording = False
        self.buffer = []
        self.detector = None
        self.thread = None
        self.should_stop = False
        self.last_gesture_time = 0
        self.gesture_cooldown = 1.0
        self.gesture_queue = queue.Queue(maxsize=10)
        self.connection_event = threading.Event()
        self.error_event = threading.Event()

_state = GestureState()

class GameWristDetector:
    def __init__(self):
        self.buffer = []
        self.recording = False
        self.start_time = 0
        
        # micro:bit address
        self.ADDRESS = "D8:A0:FA:21:8F:84"
        
        # UART service
        self.UART_SERVICE = "6e400001-b5a3-f393-e0a9-e50e24dcca9e"
        self.UART_TX_CHAR = "6e400003-b5a3-f393-e0a9-e50e24dcca9e"
        self.UART_RX_CHAR = "6e400002-b5a3-f393-e0a9-e50e24dcca9e"
        
        # THRESHOLDS - Sekarang berbeda untuk LEFT vs RIGHT
        self.thresholds = {
            'left': 85,     # Sedikit lebih rendah (gerakan natural lebih lemah)
            'right': 85,    # Sedikit lebih rendah
            'up': 100       # UP tetap sama
        }
        
        # KUNCI: Orientation mapping yang benar
        # Ini akan di-set saat kalibrasi berdasarkan posisi tangan
        self.left_direction = None   # Will be +1 or -1
        self.right_direction = None  # Will be +1 or -1
        self.axis_for_rotation = None  # 'x' or 'y'
        
        self.baseline = None
        self.client = None
        self.connected = False
        self.loop = None
        
        print(f"🎮 GESTURE DETECTOR - FIXED L/R LOGIC")
        print(f"📊 Base Thresholds: L={self.thresholds['left']}, R={self.thresholds['right']}, U={self.thresholds['up']}")
    
    async def smart_calibrate(self):
        """Kalibrasi CERDAS - Deteksi orientasi dan arah rotasi"""
        print("\n🔄 KALIBRASI PINTAR...")
        print("   Letakkan tangan rileks di samping badan")
        print("   Tunggu 3 detik...")
        
        samples = []
        
        def cal_handler(sender, data):
            try:
                message = data.decode('utf-8').strip()
                if "," in message:
                    parts = message.split(",")
                    if len(parts) == 3:
                        x = int(parts[0])
                        y = int(parts[1]) 
                        z = int(parts[2])
                        samples.append([x, y, z])
            except:
                pass
        
        await self.client.start_notify(self.UART_RX_CHAR, cal_handler)
        await asyncio.sleep(3)
        await self.client.stop_notify(self.UART_RX_CHAR)
        
        if len(samples) < 10:
            print("⚠️  Sampel terlalu sedikit, gunakan default")
            return np.array([0, 0, 0])
        
        # Ambil rata-rata posisi rest
        baseline = np.mean(samples[-10:], axis=0)
        
        print(f"\n📊 BASELINE: X={baseline[0]:.0f}, Y={baseline[1]:.0f}, Z={baseline[2]:.0f}")
        
        # ============================================
        # DETEKSI ORIENTASI BERDASARKAN POSISI REST
        # ============================================
        
        # Logika:
        # - Jika Z tinggi (~1000) → layar menghadap atas → rotasi mengubah Y
        # - Jika Y tinggi → layar menghadap samping → rotasi mengubah X
        # - Jika X tinggi → orientasi lain
        
        abs_x = abs(baseline[0])
        abs_y = abs(baseline[1])
        abs_z = abs(baseline[2])
        
        print(f"\n🧭 ANALISIS ORIENTASI:")
        
        if abs_z > max(abs_x, abs_y):
            # Z dominan - layar menghadap atas/bawah
            self.axis_for_rotation = 'y'
            
            # Tentukan arah: positif Y = kiri atau kanan?
            # Dengan asumsi micro:bit di tangan kanan, layar atas:
            # Rotasi CCW (kiri) → Y meningkat
            # Rotasi CW (kanan) → Y menurun
            
            if baseline[2] > 0:  # Layar menghadap atas
                self.left_direction = 1   # dy positif = kiri
                self.right_direction = -1  # dy negatif = kanan
                print(f"   ✓ Layar ATAS → Rotasi di axis Y")
                print(f"   ✓ LEFT = Y naik (+), RIGHT = Y turun (-)")
            else:  # Layar menghadap bawah
                self.left_direction = -1
                self.right_direction = 1
                print(f"   ✓ Layar BAWAH → Rotasi di axis Y (inverted)")
                print(f"   ✓ LEFT = Y turun (-), RIGHT = Y naik (+)")
        
        elif abs_y > max(abs_x, abs_z):
            # Y dominan - layar menghadap samping luar
            self.axis_for_rotation = 'x'
            
            if baseline[1] > 0:
                self.left_direction = -1
                self.right_direction = 1
                print(f"   ✓ Layar LUAR → Rotasi di axis X")
                print(f"   ✓ LEFT = X turun (-), RIGHT = X naik (+)")
            else:
                self.left_direction = 1
                self.right_direction = -1
                print(f"   ✓ Layar DALAM → Rotasi di axis X (inverted)")
                print(f"   ✓ LEFT = X naik (+), RIGHT = X turun (-)")
        
        else:
            # X dominan atau tidak jelas
            self.axis_for_rotation = 'y'
            self.left_direction = 1
            self.right_direction = -1
            print(f"   ⚠️  Orientasi tidak standar, gunakan default Y-axis")
        
        print(f"\n✅ KALIBRASI SELESAI")
        print(f"   Axis: {self.axis_for_rotation.upper()}")
        print(f"   LEFT: {'+' if self.left_direction > 0 else '-'} | RIGHT: {'+' if self.right_direction > 0 else '-'}")
        
        return baseline
    
    def detect_gesture_fixed(self):
        """Deteksi dengan logika BENAR - tidak akan kebalik"""
        if len(self.buffer) < 5:
            return None
        
        data = np.array(self.buffer)
        
        # Rata-rata awal dan akhir
        first_avg = np.mean(data[:3], axis=0)
        last_avg = np.mean(data[-3:], axis=0)
        
        dx = last_avg[0] - first_avg[0]
        dy = last_avg[1] - first_avg[1]
        dz = last_avg[2] - first_avg[2]
        
        # DEBUG - tampilkan detail
        print(f"\n[DEBUG] Raw changes: dx={dx:.0f}, dy={dy:.0f}, dz={dz:.0f}")
        
        # ============================================
        # PRIORITAS 1: UP (paling mudah, selalu benar)
        # ============================================
        if dz > self.thresholds['up']:
            print(f"[DET] ✓ UP: dz={dz:.0f} > {self.thresholds['up']}")
            return 'up'
        
        # ============================================
        # PRIORITAS 2: LEFT/RIGHT dengan logika BENAR
        # ============================================
        
        # Pilih axis yang tepat
        if self.axis_for_rotation == 'y':
            rotation_value = dy
            axis_name = "Y"
        else:
            rotation_value = dx
            axis_name = "X"
        
        print(f"[DEBUG] Rotation axis: {axis_name}, value: {rotation_value:.0f}")
        print(f"[DEBUG] LEFT direction: {self.left_direction}, RIGHT direction: {self.right_direction}")
        
        # Cek LEFT berdasarkan arah yang sudah dikalibrasi
        if self.left_direction > 0:
            # LEFT = nilai positif
            if rotation_value > self.thresholds['left']:
                print(f"[DET] ✓ LEFT: {axis_name}={rotation_value:.0f} > {self.thresholds['left']}")
                return 'left'
        else:
            # LEFT = nilai negatif
            if rotation_value < -self.thresholds['left']:
                print(f"[DET] ✓ LEFT: {axis_name}={rotation_value:.0f} < -{self.thresholds['left']}")
                return 'left'
        
        # Cek RIGHT berdasarkan arah yang sudah dikalibrasi
        if self.right_direction > 0:
            # RIGHT = nilai positif
            if rotation_value > self.thresholds['right']:
                print(f"[DET] ✓ RIGHT: {axis_name}={rotation_value:.0f} > {self.thresholds['right']}")
                return 'right'
        else:
            # RIGHT = nilai negatif
            if rotation_value < -self.thresholds['right']:
                print(f"[DET] ✓ RIGHT: {axis_name}={rotation_value:.0f} < -{self.thresholds['right']}")
                return 'right'
        
        print(f"[DET] ✗ No gesture detected (movement too small)")
        return None
    
    async def connect_and_listen(self):
        """Koneksi dan loop utama"""
        print(f"\n🔗 Menghubungkan ke micro:bit...")
        
        try:
            self.client = BleakClient(self.ADDRESS, timeout=30.0)
            await self.client.connect()
            await asyncio.sleep(1.5)
            
            self.connected = True
            _state.is_connected = True
            _state.connection_event.set()
            
            print("✅ TERHUBUNG!")
            
            # Kalibrasi PINTAR
            self.baseline = await self.smart_calibrate()
            
            print(f"\n🎮 GAME MODE AKTIF")
            print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
            print(f"📱 Tombol A = Mulai Rekam")
            print(f"📱 Tombol B = Stop & Deteksi")
            print(f"\n💡 TIPS:")
            print(f"   • UP: Angkat tangan lurus ke atas")
            print(f"   • LEFT: Putar pergelangan ke KIRI (telapak naik)")
            print(f"   • RIGHT: Putar pergelangan ke KANAN (telapak turun)")
            print(f"   • Gerakan harus JELAS dan tidak terlalu cepat")
            print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n")
            
            # Handler UART
            def uart_handler(sender, data):
                try:
                    message = data.decode('utf-8').strip()
                    
                    if message == "A":
                        if not self.recording:
                            self.recording = True
                            _state.is_recording = True
                            self.buffer = []
                            self.start_time = time.time()
                            print(f"\n[REC] 🔴 RECORDING...")
                    
                    elif message == "B":
                        if self.recording:
                            self.recording = False
                            _state.is_recording = False
                            
                            duration = time.time() - self.start_time
                            print(f"[REC] 🟢 STOP ({len(self.buffer)} samples, {duration:.1f}s)")
                            
                            # Deteksi dengan logika FIXED
                            gesture = self.detect_gesture_fixed()
                            
                            if gesture:
                                try:
                                    _state.gesture_queue.put_nowait(gesture)
                                    print(f"\n✅ DETECTED: {gesture.upper()}")
                                    print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n")
                                except queue.Full:
                                    pass
                            else:
                                print(f"\n❌ NO GESTURE (gerakan terlalu lemah)")
                                print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n")
                            
                            self.buffer = []
                    
                    elif "," in message and self.recording:
                        if len(self.buffer) < 25:  # Max 25 sampel
                            try:
                                parts = message.split(",")
                                if len(parts) == 3:
                                    x = int(parts[0])
                                    y = int(parts[1])
                                    z = int(parts[2])
                                    
                                    # Kurangi baseline
                                    if self.baseline is not None:
                                        x -= int(self.baseline[0])
                                        y -= int(self.baseline[1])
                                        z -= int(self.baseline[2])
                                    
                                    self.buffer.append([x, y, z])
                                    
                                    # Tampilkan progress
                                    if len(self.buffer) % 5 == 0:
                                        print(f"[REC] {len(self.buffer)} samples...", end='\r')
                            except:
                                pass
                
                except Exception as e:
                    print(f"[ERR] Handler: {e}")
            
            await self.client.start_notify(self.UART_RX_CHAR, uart_handler)
            
            # Loop utama
            while not _state.should_stop:
                await asyncio.sleep(0.1)
            
            await self.client.stop_notify(self.UART_RX_CHAR)
            await self.client.disconnect()
            
        except Exception as e:
            print(f"❌ CONNECTION FAILED: {e}")
            _state.error_event.set()
        finally:
            self.connected = False
            _state.is_connected = False
    
    def disconnect(self):
        self.connected = False
        _state.is_connected = False


# ============================================
# PUBLIC API
# ============================================

def start_gesture_detection(timeout=30):
    """Mulai gesture detection"""
    if _state.thread and _state.thread.is_alive():
        stop_gesture_detection()
        time.sleep(1)
    
    _state.should_stop = False
    _state.latest_gesture = None
    _state.is_connected = False
    _state.is_recording = False
    _state.connection_event.clear()
    _state.error_event.clear()
    
    while not _state.gesture_queue.empty():
        try:
            _state.gesture_queue.get_nowait()
        except:
            pass
    
    def run_detector():
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            detector = GameWristDetector()
            _state.detector = detector
            _state.loop = loop
            
            loop.run_until_complete(detector.connect_and_listen())
        except Exception as e:
            print(f"❌ Error in detector thread: {e}")
            _state.error_event.set()
        finally:
            try:
                if loop.is_running():
                    loop.stop()
                loop.close()
            except:
                pass
    
    _state.thread = threading.Thread(target=run_detector, daemon=True)
    _state.thread.start()
    
    print(f"⏳ Waiting for connection...")
    connected = _state.connection_event.wait(timeout=timeout)
    
    if connected:
        print("✅ Gesture detection STARTED\n")
        return True
    else:
        print("❌ Connection timeout")
        stop_gesture_detection()
        return False

def get_gesture(timeout=0.1):
    """Ambil gesture dari queue"""
    try:
        gesture = _state.gesture_queue.get(timeout=timeout)
        return gesture
    except queue.Empty:
        return None
    except Exception as e:
        print(f"Error getting gesture: {e}")
        return None

def predict_gesture():
    """Alias untuk get_gesture"""
    return get_gesture(timeout=0)

def is_connected():
    """Cek apakah masih terhubung"""
    return _state.is_connected and not _state.should_stop

def is_recording():
    """Cek apakah sedang merekam"""
    return _state.is_recording

def stop_gesture_detection():
    """Stop gesture detection"""
    print("\n🛑 Stopping gesture detection...")
    _state.should_stop = True
    
    if _state.thread and _state.thread.is_alive():
        _state.thread.join(timeout=3)
    
    _state.is_connected = False
    _state.is_recording = False
    _state.latest_gesture = None
    _state.detector = None
    _state.thread = None
    
    print("✅ Gesture detection stopped\n")

def set_thresholds(left=85, right=85, up=100):
    """Set threshold untuk tuning"""
    if _state.detector:
        _state.detector.thresholds = {
            'left': left,
            'right': right,
            'up': up
        }
        print(f"\n📊 THRESHOLDS UPDATED:")
        print(f"   LEFT:  {left}")
        print(f"   RIGHT: {right}")
        print(f"   UP:    {up}\n")
    else:
        print("⚠️  Detector not active")

def get_thresholds():
    """Ambil threshold saat ini"""
    if _state.detector:
        return _state.detector.thresholds.copy()
    return None

def get_orientation_info():
    """Ambil info orientasi untuk debugging"""
    if _state.detector:
        return {
            'axis': _state.detector.axis_for_rotation,
            'left_dir': _state.detector.left_direction,
            'right_dir': _state.detector.right_direction,
            'baseline': _state.detector.baseline
        }
    return None


# ============================================
# TEST MODE
# ============================================

if __name__ == "__main__":
    import os
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("🎯 GESTURE DETECTOR - ACCURACY TEST")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    
    print("\n⚠️  SETUP:")
    print("1. Pakai micro:bit di pergelangan tangan")
    print("2. Tangan rileks di samping badan saat kalibrasi")
    print("3. LEFT: Putar ke kiri (telapak naik)")
    print("4. RIGHT: Putar ke kanan (telapak turun)")
    print("5. UP: Angkat tangan ke atas\n")
    
    if start_gesture_detection(timeout=20):
        print("✅ System ready! Testing accuracy...\n")
        
        # Tampilkan orientasi yang terdeteksi
        info = get_orientation_info()
        if info:
            print(f"📊 DETECTED ORIENTATION:")
            print(f"   Rotation Axis: {info['axis'].upper()}")
            print(f"   LEFT = {'+' if info['left_dir'] > 0 else '-'}")
            print(f"   RIGHT = {'+' if info['right_dir'] > 0 else '-'}")
            print(f"   Baseline: X={info['baseline'][0]:.0f}, Y={info['baseline'][1]:.0f}, Z={info['baseline'][2]:.0f}")
        print()
        
        results = {
            'left': {'total': 0, 'correct': 0},
            'right': {'total': 0, 'correct': 0},
            'up': {'total': 0, 'correct': 0}
        }
        
        try:
            print("🎮 START TESTING (Ctrl+C to finish)")
            print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n")
            
            while True:
                gesture = get_gesture(timeout=0.1)
                
                if gesture:
                    total_tests = sum(r['total'] for r in results.values())
                    total_correct = sum(r['correct'] for r in results.values())
                    
                    print(f"\n{'='*50}")
                    print(f"Test #{total_tests + 1}: Detected '{gesture.upper()}'")
                    print(f"{'='*50}")
                    
                    answer = input("Was this CORRECT? (y/n/s to skip): ").lower()
                    
                    if answer == 's':
                        print("⏭️  Skipped")
                        continue
                    
                    results[gesture]['total'] += 1
                    
                    if answer == 'y':
                        results[gesture]['correct'] += 1
                        print("✅ Correct!")
                    else:
                        print("❌ Wrong!")
                        actual = input("What was the ACTUAL gesture? (left/right/up): ").lower()
                        if actual in ['left', 'right', 'up']:
                            print(f"💡 Should have been: {actual.upper()}")
                    
                    # Update statistik
                    total_tests = sum(r['total'] for r in results.values())
                    total_correct = sum(r['correct'] for r in results.values())
                    
                    print(f"\n📊 STATISTICS:")
                    for gesture_type in ['left', 'right', 'up']:
                        r = results[gesture_type]
                        if r['total'] > 0:
                            acc = (r['correct'] / r['total']) * 100
                            print(f"   {gesture_type.upper():5s}: {r['correct']}/{r['total']} = {acc:.0f}%")
                    
                    if total_tests > 0:
                        overall_acc = (total_correct / total_tests) * 100
                        print(f"\n   OVERALL: {total_correct}/{total_tests} = {overall_acc:.1f}%")
                    print()
        
        except KeyboardInterrupt:
            print(f"\n\n{'='*50}")
            print("📊 FINAL RESULTS")
            print(f"{'='*50}")
            
            for gesture_type in ['left', 'right', 'up']:
                r = results[gesture_type]
                if r['total'] > 0:
                    acc = (r['correct'] / r['total']) * 100
                    print(f"{gesture_type.upper():5s}: {r['correct']}/{r['total']} = {acc:.1f}%")
            
            total_tests = sum(r['total'] for r in results.values())
            total_correct = sum(r['correct'] for r in results.values())
            
            if total_tests > 0:
                overall_acc = (total_correct / total_tests) * 100
                print(f"\nOVERALL ACCURACY: {overall_acc:.1f}%")
            
            # Tampilkan threshold yang digunakan
            thresholds = get_thresholds()
            if thresholds:
                print(f"\n🎯 THRESHOLDS USED:")
                print(f"   LEFT:  {thresholds['left']}")
                print(f"   RIGHT: {thresholds['right']}")
                print(f"   UP:    {thresholds['up']}")
            
            print(f"{'='*50}\n")
        
        finally:
            stop_gesture_detection()
    
    else:
        print("\n❌ Failed to connect")