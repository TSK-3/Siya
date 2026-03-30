from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app import schemas, crud
from app.baseline import try_update_baseline
from app.anomaly import score_reading
from app.alerts import maybe_send_alert
 
router = APIRouter()
 
@router.post('/reading', response_model=schemas.VitalResponse)
async def ingest_vital(payload: schemas.VitalPayload, db: AsyncSession = Depends(get_db)):
 
    # 1. Reject motion-contaminated readings (flagged by ESP32 firmware)
    if payload.is_motion:
        raise HTTPException(status_code=422, detail='Motion artifact — reading discarded')
 
    # 2. Get this patient's current baseline
    baseline = await crud.get_baseline(payload.patient_id, db)
    if not baseline:
        raise HTTPException(status_code=404, detail='Patient baseline not found')
 
    # 3. Score the reading against baseline + LSTM
    anomaly_score, is_anomaly = await score_reading(payload, baseline, db)
 
    # 4. Save to database
    reading = await crud.save_reading(payload, anomaly_score, is_anomaly, db)
 
    # 5. Attempt baseline update (checks for stable windows)
    await try_update_baseline(payload.patient_id, db)
 
    # 6. Send alert if anomaly detected
    if is_anomaly:
        patient = await crud.get_patient(payload.patient_id, db)
        await maybe_send_alert(patient, payload, anomaly_score, db)
 
    return reading
 
 
@router.get('/history/{patient_id}')
async def get_history(patient_id: int, limit: int = 60, db: AsyncSession = Depends(get_db)):
    return await crud.get_readings(patient_id, limit, db)
