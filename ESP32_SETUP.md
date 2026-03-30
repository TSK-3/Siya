# ESP32 Integration Setup Guide

## Overview
The application now continuously polls your ESP32 wearable device and automatically ingests vital readings. Data flows:

```
ESP32 (/data endpoint) 
  → FastAPI Background Task (polls every 1s)
    → Transforms to VitalPayload
      → Scores with LSTM model
        → Saves to database
          → Triggers alerts if anomaly
```

## Setup Steps

### 1. Install Dependencies
Add `httpx` to your environment for async HTTP requests:
```bash
pip install httpx
```

Or add to requirements.txt:
```
httpx>=0.23.0
```

### 2. Configure ESP32 Connection
Create a `.env` file in the project root (or edit existing):

```env
# ESP32 Configuration
ESP32_ENABLED=true
ESP32_URL=http://192.168.4.1
ESP32_POLL_INTERVAL=1
ESP32_PATIENT_ID=1
ESP32_TIMEOUT=5
```

**Configuration Options:**
- `ESP32_ENABLED`: Set to `false` to disable polling without code changes
- `ESP32_URL`: IP address of ESP32 (default: 192.168.4.1)
- `ESP32_POLL_INTERVAL`: Seconds between polls (default: 1)
- `ESP32_PATIENT_ID`: Patient ID to associate readings with (default: 1)
- `ESP32_TIMEOUT`: HTTP request timeout in seconds (default: 5)

### 3. Connect to ESP32 WiFi
The ESP32 creates a WiFi hotspot. Connect your computer to it:
- **SSID**: `Siya_ESP32`
- **Password**: `12345678`

### 4. Test the Connection
Before starting the full app, verify ESP32 connectivity:

```bash
python test_esp32.py
```

This script will:
- Attempt 5 connections to the ESP32
- Display raw sensor values
- Verify data transformation
- Show any validation errors

**Expected output:**
```
Testing ESP32 at: http://192.168.4.1
Poll interval: 1s
Patient ID: 1
------------------------------------------------------------

[1] Fetching ESP32 data...
✓ Connected successfully!
  Temperature: 36.5°C
  Sweat: 2.1%
  HR: 75 bpm (valid: true)
  SpO2: 98% (valid: true)
  Roll: 0.5°, Pitch: 1.2°
  Tremor: 0.002
  IR Raw: 45000

✓ Data transformation successful!
  Payload: {...}
```

### 5. Start the Application
Run your FastAPI app normally:
```bash
uvicorn app.main:app --reload
```

On startup, you'll see:
```
INFO:app.main:Starting ESP32 polling task: http://192.168.4.1
```

The polling task will run continuously in the background.

## Data Flow Details

### Raw ESP32 Data (from `/data` endpoint)
```json
{
  "temp": 36.5,
  "sweat": 2.1,
  "roll": 0.5,
  "pitch": 1.2,
  "tremor": 0.002,
  "hr": 75,
  "hr_valid": true,
  "spo2": 98,
  "spo2_valid": true,
  "ir_raw": 45000
}
```

### Transformed to VitalPayload
```json
{
  "patient_id": 1,
  "hr": 75.0,
  "spo2": 98.0,
  "temperature": 36.5,
  "tremor": 0.002,
  "bp": 122.5,
  "sweat": 2.1,
  "is_motion": false
}
```

**Transformations:**
- `temp` → `temperature`
- `roll`/`pitch` → `is_motion` (flagged if > 30°)
- `hr` + `spo2` → `bp` (estimated: 120 + (HR-70)*0.5 - (SpO2-98)*2)
- Validates all ranges before accepting

### Processing Pipeline
Once data reaches your app:
1. **Anomaly Scoring**: Compared against patient baseline + LSTM model
2. **Database Save**: Stored in `vital_readings` table
3. **Baseline Update**: Checks if 60 stable readings collected
4. **Alert Trigger**: Notifies doctor if anomaly detected

## Troubleshooting

### "ESP32 connection error"
```
Check:
1. Is the ESP32 powered on?
2. Are you connected to 'Siya_ESP32' WiFi?
3. Can you ping 192.168.4.1?
4. Run: curl http://192.168.4.1/data
```

### "Invalid sensor readings: HR valid=false"
```
The patient doesn't have a finger on the sensor.
Expected - sensor needs 5-10 seconds contact to stabilize.
```

### "HR out of range"
```
The heart rate reading was outside valid bounds (20-300 bpm).
Check sensor contact and try again.
```

### "Motion detected - reading discarded"
Happens when: `|roll| > 30°` or `|pitch| > 30°`
The device think the patient is moving. Keep still.

## Monitoring

View logs to see polling activity:
```bash
# In app logs, you'll see:
DEBUG:app.main:Saved reading: HR=75, SpO2=98
```

For detailed debugging, set log level:
```python
# In app/main.py
logging.basicConfig(level=logging.DEBUG)
```

## Architecture Files

**New files created:**
- `app/esp32_integration.py` - Core polling & transformation logic
- `app/esp32_config.py` - Configuration loader
- `test_esp32.py` - Connection testing script
- `.env.esp32.example` - Configuration template

**Modified files:**
- `app/main.py` - Added background polling task on startup

## Quick Reference

| Feature | Details |
|---|---|
| Poll Rate | 1 Hz (1 reading/second) |
| Latency | ~1-2 seconds from ESP32 to database |
| Failure Handling | Automatic retry every 1s, no crash |
| Validation | Ranges checked before accepting |
| Motion Detection | Gyroscope-based (roll/pitch thresholds) |
| BP Estimation | Derived from HR + SpO2 |
