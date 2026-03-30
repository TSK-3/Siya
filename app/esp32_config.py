"""
Configuration for ESP32 integration
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ESP32 Configuration
ESP32_ENABLED = os.getenv("ESP32_ENABLED", "true").lower() == "true"
ESP32_URL = os.getenv("ESP32_URL", "http://192.168.4.1")  # Default ESP32 IP
ESP32_POLL_INTERVAL = int(os.getenv("ESP32_POLL_INTERVAL", "1"))  # Poll every 1 second
ESP32_PATIENT_ID = int(os.getenv("ESP32_PATIENT_ID", "1"))  # Default patient ID
ESP32_TIMEOUT = int(os.getenv("ESP32_TIMEOUT", "5"))  # Request timeout in seconds
