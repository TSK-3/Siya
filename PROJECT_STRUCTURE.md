# Siya Wearable Monitoring System - Project Structure

## 📋 Overview
A comprehensive **substance withdrawal monitoring system** using an ESP32 wearable device that tracks vital signs (heart rate, SpO2, temperature, tremors) and detects anomalies using machine learning to alert doctors.

**Tech Stack:** FastAPI (Python) + SQLAlchemy + LSTM Neural Network + Vue.js Frontend

---

## 🗂️ Directory Structure

```
ml_service/
├── app/                          # Core FastAPI application
├── routers/                       # API endpoint routers
├── model/                         # ML model & training
├── migrations/                    # Database migrations (Alembic)
├── Scalers/                       # Data normalization files
├── .venv/                         # Python virtual environment
├── Downloads/                     # React frontend (siya-patient-monitoring)
└── [config & root files]
```

---

## 📁 File-by-File Reference

### **Root Level Files**

| File | Purpose |
|------|---------|
| `.env` | Environment variables (DB URL, Twilio tokens, ESP32 config) |
| `.env.esp32.example` | Template for ESP32 configuration |
| `.gitignore` | Git ignore patterns |
| `requirements.txt` | Python dependencies |
| `alembic.ini` | Database migration configuration |
| `esp_code.cp` | Arduino ESP32 firmware code (C++) |
| `IMPLEMENTATION_SUMMARY.py` | Integration summary script |
| `test_esp32.py` | ESP32 connectivity test tool |
| `setup_esp32_deps.py` | Dependency installation helper |
| `preprocessing.py` | Data preprocessing utilities |
| `alert.py` | Alert triggering logic (Twilio SMS) |
| `main.py` | Legacy main entry point |
| `README.md` | Project overview |
| `PROJECT_STRUCTURE.md` | This file |

---

## 📂 `/app/` - Core Application

### Database & Models
| File | Purpose |
|------|---------|
| `database.py` | SQLAlchemy async engine, session management, Base class |
| `models.py` | ORM models: `Patient`, `VitalReading`, `PatientBaseline`, `Alert` |

### API & Schemas
| File | Purpose |
|------|---------|
| `main.py` | FastAPI app initialization, CORS setup, ESP32 polling background task |
| `schemas.py` | Pydantic validation models (`VitalPayload`, `VitalResponse`, etc.) |
| `crud.py` | Database CRUD operations (create, read, update patient data) |

### Business Logic
| File | Purpose |
|------|---------|
| `anomaly.py` | Anomaly detection: Z-score baseline comparison + LSTM scoring |
| `baseline.py` | Patient baseline tracking (60-reading moving window) |
| `alerts.py` | SMS alert generation via Twilio when anomalies detected |

### ESP32 Integration
| File | Purpose |
|------|---------|
| `esp32_config.py` | Configuration loader from `.env` for ESP32 settings |
| `esp32_integration.py` | ESP32 polling & data transformation (`fetch_esp32_data`, `transform_esp32_to_vital_payload`) |

### Utilities
| File | Purpose |
|------|---------|
| `__init__.py` | Package initialization |

---

## 🔌 `/routers/` - API Endpoints

| File | Purpose |
|------|---------|
| `vitals.py` | `POST /vitals/reading` - Ingest sensor data; `GET /vitals/history/{patient_id}` - Retrieve readings |

*(Additional routers for patients and alerts referenced in main.py)*

---

## 🤖 `/model/` - Machine Learning

| File | Purpose |
|------|---------|
| `train.py` | LSTM neural network training script (30-timestep, 6-feature input) |
| `model.pth` | Pre-trained PyTorch LSTM weights (~1-2MB) |
| `scaler.pkl` | StandardScaler for feature normalization |
| `training_data_6feat.csv` | Labeled training data (2000 samples × 30 timesteps) |
| `X_train.npy` | Training features (numpy array) |
| `y_train.npy` | Training labels (numpy array) |

**Model Details:**
- Architecture: 2-layer LSTM → Dropout → Fully Connected
- Input: 30 timesteps × 6 features (HR, SpO2, Temp, Gyro, Sweat, BP)
- Output: 4 classes (Normal, Intoxication, Withdrawal, Overdose)
- Trained on synthetic withdrawal data

---

## 🗄️ `/migrations/` - Database Schema

| File | Purpose |
|------|---------|
| `env.py` | Alembic migration environment configuration |
| `script.py.mako` | Migration script template |
| `README` | Migration instructions |

*(Database auto-initializes from SQLAlchemy models on app startup)*

---

## 🎨 `/Downloads/siya-patient-monitoring/` - React Frontend

Separate React + TypeScript + Vite frontend project for doctor dashboard:
- Real-time vital monitoring
- Patient enrollment & records
- Alert notifications
- Historical data visualization

---

## 📊 `/Scalers/` - Feature Normalization

Stores pre-computed data scalers for normalizing sensor readings:
- Heart rate normalization
- Temperature normalization
- Other vital sign scalers

---

## 🔧 Configuration Files

### `.env` Structure
```env
# Database
DATABASE_URL=sqlite+aiosqlite:///./test.db

# Twilio (SMS Alerts)
TWILIO_ACCOUNT_SID=...
TWILIO_AUTH_TOKEN=...
TWILIO_FROM_NUMBER=+1...
DOCTOR_PHONE=+1...
SECRET_KEY=...

# ESP32 Configuration
ESP32_ENABLED=true
ESP32_URL=http://192.168.4.1
ESP32_POLL_INTERVAL=1
ESP32_PATIENT_ID=1
ESP32_TIMEOUT=5
```

---

## 🔄 Data Flow

```
ESP32 Wearable Device
    ↓ (WiFi: Siya_ESP32)
ESP32 /data endpoint
    ↓ (HTTP GET every 1s)
app/main.py → poll_esp32_continuously()
    ↓
app/esp32_integration.py
    ├─ fetch_esp32_data() [Connect & validate]
    └─ transform_esp32_to_vital_payload() [Map fields]
    ↓
app/routers/vitals.py → /vitals/reading (POST)
    ├─ app/baseline.py [Get patient baseline]
    ├─ app/anomaly.py [Score with LSTM]
    ├─ app/crud.py [Save to DB]
    ├─ app/baseline.py [Update if stable]
    └─ app/alerts.py [Send SMS if anomaly]
    ↓
SQLAlchemy ORM → SQLite
    ↓
React Frontend (GET /vitals/history/{patient_id})
```

---

## 🚀 Running the Application

### 1. **Install Dependencies**
```bash
pip install -r requirements.txt
# or
python setup_esp32_deps.py
```

### 2. **Configure ESP32**
Update `.env`:
```env
ESP32_ENABLED=true
ESP32_URL=http://192.168.4.1
ESP32_PATIENT_ID=1
```

### 3. **Test ESP32 Connection**
```bash
python test_esp32.py
```

### 4. **Start FastAPI Server**
```bash
uvicorn app.main:app --reload
```

**Server runs on:** `http://localhost:8000`

### 5. **API Documentation**
- Swagger: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

---

## 📡 Key APIs

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/vitals/reading` | POST | Ingest sensor reading |
| `/vitals/history/{patient_id}` | GET | Get patient's vital history |
| `/patients/` | POST | Create new patient |
| `/alerts/` | GET | Retrieve alerts |

---

## 📊 Database Schema

### Tables (SQLAlchemy Models)
- **patients** - Patient enrollment info + substance type + severity
- **vital_readings** - Individual sensor readings with timestamps
- **patient_baselines** - Statistical baselines per patient
- **alerts** - SMS alert history

---

## 🔐 Key Features

✅ **Real-time Monitoring** - 1 Hz polling from ESP32
✅ **Anomaly Detection** - LSTM-based classification + Z-score baseline
✅ **Automatic Alerts** - SMS to doctor on detected anomalies
✅ **Baseline Tracking** - 60-reading stabilization window
✅ **Motion Detection** - Rejects motion-contaminated readings
✅ **Web Dashboard** - React frontend for doctors
✅ **Configurable** - .env-based configuration

---

## 📝 Development Notes

- **Backend:** FastAPI (async/await throughout)
- **ORM:** SQLAlchemy with async sessions
- **ML:** PyTorch LSTM model (model.pth)  
- **Hardware:** ESP32 microcontroller with MAX30102 + MPU6050 + DS18B20 sensors
- **Communication:** REST API + WiFi (ESP32 softAP)
- **Alerts:** Twilio SMS integration
- **Database:** SQLite (development) / PostgreSQL (production)

---

## 🔗 Related Files

- [ESP32_SETUP.md](ESP32_SETUP.md) - ESP32 setup & troubleshooting guide
- [IMPLEMENTATION_SUMMARY.py](IMPLEMENTATION_SUMMARY.py) - Integration status
- [esp_code.cp](esp_code.cp) - ESP32 firmware source code

---

**Last Updated:** March 31, 2026
