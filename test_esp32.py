#!/usr/bin/env python3
"""
ESP32 Integration Setup & Testing Script
Use this to verify your ESP32 is connected and sending data correctly
"""

import asyncio
import sys
import os
import json
import logging
sys.path.insert(0, os.path.dirname(__file__))

# Configure logging to see errors
logging.basicConfig(level=logging.DEBUG, format='%(name)s - %(levelname)s: %(message)s')

from app import esp32_integration, esp32_config


async def test_esp32_connection():
    """Test connection to ESP32 and verify data format"""
    print(f"Testing ESP32 at: {esp32_config.ESP32_URL}")
    print(f"Poll interval: {esp32_config.ESP32_POLL_INTERVAL}s")
    print(f"Patient ID: {esp32_config.ESP32_PATIENT_ID}")
    print("-" * 60)
    
    for i in range(5):
        print(f"\n[{i+1}] Fetching ESP32 data...")
        esp32_data = await esp32_integration.fetch_esp32_data(
            esp32_config.ESP32_URL,
            timeout=esp32_config.ESP32_TIMEOUT
        )
        
        if esp32_data:
            print(f"✓ Connected successfully!")
            print(f"  Temperature: {esp32_data.temp:.2f}°C")
            print(f"  Sweat: {esp32_data.sweat:.1f}%")
            print(f"  HR: {esp32_data.hr} bpm (valid: {esp32_data.hr_valid})")
            print(f"  SpO2: {esp32_data.spo2}% (valid: {esp32_data.spo2_valid})")
            print(f"  Roll: {esp32_data.roll:.1f}°, Pitch: {esp32_data.pitch:.1f}°")
            print(f"  Tremor: {esp32_data.tremor:.3f}")
            print(f"  IR Raw: {esp32_data.ir_raw}")
            
            # Try to transform
            vital = esp32_integration.transform_esp32_to_vital_payload(
                esp32_data,
                patient_id=esp32_config.ESP32_PATIENT_ID
            )
            
            if vital:
                print(f"\n✓ Data transformation successful!")
                print(f"  Payload: {vital.json(indent=2)}")
            else:
                print(f"\n✗ Data transformation failed (validation error)")
        else:
            print(f"✗ Failed to connect to ESP32")
            print(f"  Check that:")
            print(f"  1. ESP32_URL is correct: {esp32_config.ESP32_URL}")
            print(f"  2. ESP32 is powered and running")
            print(f"  3. Your computer is connected to 'Siya_ESP32' WiFi network")
            print(f"  4. There are no firewall blocks")
        
        if i < 4:
            await asyncio.sleep(2)


if __name__ == "__main__":
    print("ESP32 Integration Tester\n")
    asyncio.run(test_esp32_connection())
