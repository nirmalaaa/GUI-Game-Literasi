import asyncio
from bleak import BleakScanner
import sys

async def test():
    print("🔍 Scanning for micro:bit BLE...")
    print("Make sure 'No Pairing Required' is selected in MakeCode!")
    print()
    
    devices = await BleakScanner.discover(timeout=8.0, return_adv=True)
    
    microbits = []
    
    for device, adv_data in devices.values():
        name = device.name or ""
        
        # Cek micro:bit berdasarkan berbagai kriteria
        is_microbit = (
            "microbit" in name.lower() or 
            "bbc" in name.lower() or
            device.address.upper().startswith(("F5:", "E3:", "D2:", "C5:", "B6:"))
        )
        
        if is_microbit:
            microbits.append((device, adv_data))
    
    if microbits:
        print(f"✅ Found {len(microbits)} micro:bit(s):")
        print("-" * 50)
        
        for i, (device, adv_data) in enumerate(microbits, 1):
            print(f"{i}. {device.name or 'Unnamed'} [{device.address}]")
            print(f"   RSSI: {adv_data.rssi} dBm (closer = better)")
            
            if adv_data.service_uuids:
                print(f"   Services: {', '.join(adv_data.service_uuids[:2])}")
            
            # Test koneksi cepat
            print(f"   Test: bleak_test.py {device.address}")
        
        print("\n📝 Copy address untuk program utama!")
        
        # Coba konek ke micro:bit pertama
        if microbits:
            address = microbits[0][0].address
            print(f"\n🔗 Testing connection to {address}...")
            
            try:
                from bleak import BleakClient
                async with BleakClient(address, timeout=5.0) as client:
                    print(f"   ✅ Connected!")
                    print(f"   Name: {microbits[0][0].name}")
                    
                    # Get services
                    services = await client.get_services()
                    print(f"   Services found: {len(services.services)}")
                    
                    # Cari UART service
                    uart_found = False
                    for service in services.services:
                        if "6e40" in str(service.uuid).lower():
                            print(f"   ✅ Nordic UART Service: {service.uuid}")
                            uart_found = True
                    
                    if not uart_found:
                        print("   ⚠️  Nordic UART Service not found!")
                        print("   Make sure bluetooth.startUartService() is in micro:bit code")
                    
            except Exception as e:
                print(f"   ❌ Connection failed: {e}")
    
    else:
        print("❌ NO MICRO:BIT FOUND!")
        print("\n🔧 DEBUG INFO:")
        print(f"   Total BLE devices found: {len(devices)}")
        
        if devices:
            print("\n   First 10 devices (for debugging):")
            for i, (device, adv_data) in enumerate(list(devices.values())[:10], 1):
                print(f"   {i}. {device.name or 'No Name'} [{device.address}]")
        
        print("\n💡 POSSIBLE FIXES:")
        print("   1. In MakeCode: Select 'No Pairing Required'")
        print("   2. Add 'bluetooth.startUartService()' to micro:bit code")
        print("   3. Press RESET button on micro:bit after flashing")
        print("   4. Try powering micro:bit with BATTERY (not USB)")
        print("   5. Forget old micro:bit in Windows Bluetooth settings")

if __name__ == "__main__":
    asyncio.run(test())