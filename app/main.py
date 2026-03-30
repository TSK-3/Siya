# app/main.py
import asyncio
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from routers import vitals, patients, alerts
from app import esp32_integration, esp32_config
from app.database import get_db

logger = logging.getLogger(__name__)

app = FastAPI(title='WithdrawWatch API', version='1.0.0')

# Allow the React frontend to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=['http://localhost:3000', 'https://your-vercel-app.vercel.app'],
    allow_methods=['*'],
    allow_headers=['*'],
)

@app.on_event('startup')
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Start ESP32 polling task if enabled
    if esp32_config.ESP32_ENABLED:
        logger.info(f"Starting ESP32 polling task: {esp32_config.ESP32_URL}")
        asyncio.create_task(poll_esp32_continuously())
    else:
        logger.info("ESP32 polling disabled")

async def poll_esp32_continuously():
    """
    Background task that continuously polls ESP32 and posts data to vitals endpoint
    """
    from app.database import AsyncSessionLocal
    
    while True:
        try:
            # Fetch raw data from ESP32
            esp32_data = await esp32_integration.fetch_esp32_data(
                esp32_config.ESP32_URL,
                timeout=esp32_config.ESP32_TIMEOUT
            )
            
            if esp32_data:
                # Transform to VitalPayload
                vital_payload = esp32_integration.transform_esp32_to_vital_payload(
                    esp32_data,
                    patient_id=esp32_config.ESP32_PATIENT_ID
                )
                
                if vital_payload:
                    # Post to vitals endpoint
                    async with AsyncSessionLocal() as db:
                        try:
                            from app import crud
                            from app.baseline import try_update_baseline
                            from app.anomaly import score_reading
                            from app.alerts import maybe_send_alert
                            
                            # Score the reading
                            baseline = await crud.get_baseline(vital_payload.patient_id, db)
                            if baseline:
                                anomaly_score, is_anomaly = await score_reading(vital_payload, baseline, db)
                            else:
                                anomaly_score, is_anomaly = 0.0, False
                            
                            # Save reading
                            reading = await crud.save_reading(vital_payload, anomaly_score, is_anomaly, db)
                            logger.debug(f"Saved reading: HR={vital_payload.hr}, SpO2={vital_payload.spo2}")
                            
                            # Update baseline if needed
                            await try_update_baseline(vital_payload.patient_id, db)
                            
                            # Send alert if anomaly
                            if is_anomaly:
                                patient = await crud.get_patient(vital_payload.patient_id, db)
                                if patient:
                                    await maybe_send_alert(patient, vital_payload, anomaly_score, db)
                        
                        except Exception as e:
                            logger.error(f"Error processing ESP32 reading: {e}")
            
            # Wait for next poll interval
            await asyncio.sleep(esp32_config.ESP32_POLL_INTERVAL)
        
        except Exception as e:
            logger.error(f"ESP32 polling error: {e}")
            await asyncio.sleep(esp32_config.ESP32_POLL_INTERVAL)

app.include_router(vitals.router,   prefix='/vitals',   tags=['Vitals'])
app.include_router(patients.router, prefix='/patients', tags=['Patients'])
app.include_router(alerts.router,   prefix='/alerts',   tags=['Alerts'])