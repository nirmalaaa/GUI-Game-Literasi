"""
scan_microbit.py - Scan ALL services and characteristics
"""

import asyncio
from bleak import BleakClient, BleakScanner

ADDRESS = "D8:A0:FA:21:8F:84"

async def scan_device():
    print(f"🔍 Scanning {ADDRESS}...")
    print("="*70)
    
    try:
        async with BleakClient(ADDRESS, timeout=15.0) as client:
            print("✅ Connected!\n")
            
            # Wait for services
            await asyncio.sleep(2)
            
            # Get all services
            services = client.services
            
            print("📡 AVAILABLE SERVICES & CHARACTERISTICS:")
            print("="*70)
            
            for service in services:
                print(f"\n🔷 SERVICE: {service.uuid}")
                print(f"   Description: {service.description}")
                
                for char in service.characteristics:
                    properties = []
                    if "read" in char.properties:
                        properties.append("READ")
                    if "write" in char.properties or "write-without-response" in char.properties:
                        properties.append("WRITE")
                    if "notify" in char.properties:
                        properties.append("NOTIFY")
                    if "indicate" in char.properties:
                        properties.append("INDICATE")
                    
                    props_str = ", ".join(properties) if properties else "NONE"
                    
                    print(f"   📌 {char.uuid}")
                    print(f"      Properties: {props_str}")
                    print(f"      Description: {char.description}")
                    
                    # If it has NOTIFY, test reading it
                    if "notify" in char.properties or "indicate" in char.properties:
                        print(f"      ✅ CAN BE USED FOR NOTIFICATIONS")
            
            print("\n" + "="*70)
            print("✅ Scan complete!")
            print("\n🎯 LOOK FOR:")
            print("   - A service with 'UART' in description")
            print("   - A characteristic with NOTIFY property")
            print("   - Usually UART RX has UUID ending in ...0003")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(scan_device())