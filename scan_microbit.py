"""
scan_microbit.py - Scan untuk cari micro:bit address yang benar
Run ini dulu sebelum main game!
"""

import asyncio
from bleak import BleakScanner

async def scan_devices():
    print("🔍 Scanning for BLE devices...")
    print("=" * 60)
    
    devices = await BleakScanner.discover(timeout=10.0)
    
    microbit_found = False
    
    for device in devices:
        # Filter micro:bit devices
        if device.name and ("micro:bit" in device.name.lower() or "bbc" in device.name.lower()):
            microbit_found = True
            print(f"\n✅ MICRO:BIT FOUND!")
            print(f"   Name: {device.name}")
            print(f"   Address: {device.address}")
            print(f"\n📝 Your address is CORRECT in ml_gesture.py:")
            print(f'   self.ADDRESS = "{device.address}"')
            print("=" * 60)
    
    if not microbit_found:
        print("\n❌ No micro:bit found!")
        print("\n💡 Troubleshooting:")
        print("   1. Make sure micro:bit is powered on")
        print("   2. Flash the BLE UART code to micro:bit")
        print("   3. Check if Bluetooth is enabled on your PC")
        print("   4. Try pairing in Windows Settings first")
        print("=" * 60)
    
    print("\n📋 All BLE devices found:")
    for device in devices:
        name = device.name or 'Unknown'
        print(f"   {name}: {device.address}")

if __name__ == "__main__":
    asyncio.run(scan_devices())