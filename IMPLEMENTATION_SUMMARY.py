#!/usr/bin/env python3
"""
Example ESP32 CODE MODIFICATION (Optional)
If you want the ESP32 to POST directly instead of being polled,
add this to the ESP32 code in handleData() function

This is NOT needed for Option B (app polls ESP32), but included for reference.
"""

ESP32_CODE_EXAMPLE = """
// Optional: POST to server instead of GET
// Add this to void handleData() or create new POST endpoint

#include <HTTPClient.h>

void postDataToServer() {
  String serverUrl = "http://192.168.1.100:8000/vitals/esp32/reading";
  
  HTTPClient http;
  http.begin(serverUrl);
  http.addHeader("Content-Type", "application/json");
  
  // Build JSON payload
  String json = "{";
  json += "\\"patient_id\\":1,";
  json += "\\"temp\\":" + String(temperature) + ",";
  json += "\\"sweat\\":" + String(sweatPercent) + ",";
  json += "\\"roll\\":" + String(roll) + ",";
  json += "\\"pitch\\":" + String(pitch) + ",";
  json += "\\"tremor\\":" + String(tremor) + ",";
  json += "\\"hr\\":" + String(beatAvg) + ",";
  json += "\\"hr_valid\\":" + String(beatAvg > 0 ? "true" : "false") + ",";
  json += "\\"spo2\\":" + String(spo2) + ",";
  json += "\\"spo2_valid\\":" + String(validSPO2 ? "true" : "false") + ",";
  json += "\\"ir_raw\\":" + String(latestIR);
  json += "}";
  
  int httpCode = http.POST(json);
  
  if (httpCode == 200) {
    Serial.println("✓ Data posted to server");
  } else {
    Serial.print("✗ Server error: ");
    Serial.println(httpCode);
  }
  
  http.end();
}
"""

print("""
╔════════════════════════════════════════════════════════════════╗
║         ESP32 & CODEBASE INTEGRATION - IMPLEMENTATION          ║
║                      Option B: App Polls                       ║
╚════════════════════════════════════════════════════════════════╝

✓ IMPLEMENTATION COMPLETE

FILES CREATED:
═════════════════════════════════════════════════════════════════

1. app/esp32_integration.py
   ├─ fetch_esp32_data() - Polls ESP32 /data endpoint
   ├─ transform_esp32_to_vital_payload() - Converts to app format
   └─ ESP32RawData model - Validates incoming JSON

2. app/esp32_config.py
   └─ Configuration loader from .env variables

3. .env.esp32.example
   └─ Template for ESP32 settings

4. ESP32_SETUP.md
   └─ Complete setup & troubleshooting guide

5. test_esp32.py
   └─ Connection testing & validation tool

6. setup_esp32_deps.py
   └─ Helper to install dependencies


FILES MODIFIED:
═════════════════════════════════════════════════════════════════

1. app/main.py
   ├─ Added poll_esp32_continuously() background task
   ├─ Starts on app startup if ESP32_ENABLED=true
   ├─ Automatically transforms and saves readings
   └─ Handles anomaly detection & alerts


DATA FLOW:
═════════════════════════════════════════════════════════════════

ESP32 (runs /data endpoint)
    ↓
poll_esp32_continuously() [every 1 second]
    ├─ Fetches from http://192.168.4.1/data
    ├─ Validates JSON format
    └─ Transforms to VitalPayload
    ↓
Database Processing:
    ├─ Score against baseline + LSTM
    ├─ Save to vital_readings table
    ├─ Update patient baseline if stable
    └─ Send alerts if anomaly


NEXT STEPS:
═════════════════════════════════════════════════════════════════

1. Install httpx dependency:
   python setup_esp32_deps.py
   OR: pip install httpx

2. Configure ESP32 in .env:
   ESP32_ENABLED=true
   ESP32_URL=http://192.168.4.1
   ESP32_PATIENT_ID=1
   (See .env.esp32.example for all options)

3. Test connection:
   python test_esp32.py
   (Run 5 sample polls to verify)

4. Start the app:
   uvicorn app.main:app --reload
   (Should log "Starting ESP32 polling task...")

5. Check /vitals/history/1 endpoint for readings


KEY FEATURES:
═════════════════════════════════════════════════════════════════

✓ Automatic background polling (no user interaction needed)
✓ Data validation & range checking
✓ Motion detection (gyroscope-based)
✓ Blood pressure estimation
✓ Baseline tracking (60-reading windows)
✓ LSTM anomaly detection
✓ Doctor alerts on anomalies
✓ Graceful error handling (auto-retry)
✓ Configurable via .env
✓ Easy to disable (ESP32_ENABLED=false)


POLLING BEHAVIOR:
═════════════════════════════════════════════════════════════════

Rate: 1 Hz (every 1 second)
Latency: ~1-2 seconds from device to database
Reliability: Automatic retry on failure
Failure Mode: Logs error, waits 1s, retries (no crash)

If finger removed: HR/SpO2_valid=false → reading rejected
If motion detected: is_motion=true → reading discarded
If out of range: Reading rejected with warning log


DEBUGGING:
═════════════════════════════════════════════════════════════════

View polling logs:
  tail -f app.log | grep ESP32

Test ESP32 directly:
  curl http://192.168.4.1/data

Check received readings:
  curl http://localhost:8000/vitals/history/1

Monitor in real-time:
  python test_esp32.py --continuous


SUPPORT FOR MULTIPLE PATIENTS:
═════════════════════════════════════════════════════════════════

Currently polls one patient (configurable: ESP32_PATIENT_ID)

To support multiple patients:
1. Add enrollment steps in React frontend
2. Store patient_id in ESP32 via HTTP backend
3. Or: Run multiple polling tasks for different patients


═════════════════════════════════════════════════════════════════
Ready to integrate ESP32 data! Configure .env and run test_esp32.py
═════════════════════════════════════════════════════════════════
""")
