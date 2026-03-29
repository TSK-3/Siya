# app/crud.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.models import Patient, VitalReading, PatientBaseline, Alert
from app.schemas import VitalPayload
from datetime import datetime, timezone


# ── PATIENTS ────────────────────────────────────────────

async def create_patient(data, db: AsyncSession):
    patient = Patient(
        name         = data.name,
        age          = data.age,
        bmi          = data.bmi,
        substance    = data.substance,
        severity     = data.severity,
        ciwa_score   = data.ciwa_score,
        cows_score   = data.cows_score,
        hours_since  = data.hours_since,
        doctor_phone = data.doctor_phone
    )
    db.add(patient)
    await db.commit()
    await db.refresh(patient)
    return patient


async def get_patient(patient_id: int, db: AsyncSession):
    result = await db.execute(
        select(Patient).where(Patient.id == patient_id)
    )
    return result.scalar_one_or_none()


async def get_all_patients(db: AsyncSession):
    result = await db.execute(select(Patient))
    return result.scalars().all()


# ── VITAL READINGS ───────────────────────────────────────

async def save_reading(payload: VitalPayload, anomaly_score: float, is_anomaly: bool, db: AsyncSession):
    reading = VitalReading(
        patient_id    = payload.patient_id,
        hr            = payload.hr,
        spo2          = payload.spo2,
        temperature   = payload.temperature,
        tremor        = payload.tremor,
        bp            = payload.bp,
        sweat         = payload.sweat,
        is_motion     = payload.is_motion,
        anomaly_score = anomaly_score,
        is_anomaly    = is_anomaly
    )
    db.add(reading)
    await db.commit()
    await db.refresh(reading)
    return reading


async def get_readings(patient_id: int, limit: int, db: AsyncSession):
    result = await db.execute(
        select(VitalReading)
        .where(VitalReading.patient_id == patient_id)
        .order_by(desc(VitalReading.timestamp))
        .limit(limit)
    )
    return result.scalars().all()


# ── BASELINE ─────────────────────────────────────────────

async def get_baseline(patient_id: int, db: AsyncSession):
    result = await db.execute(
        select(PatientBaseline)
        .where(PatientBaseline.patient_id == patient_id)
    )
    return result.scalar_one_or_none()


# ── ALERTS ───────────────────────────────────────────────

async def save_alert(patient_id: int, alert_type: str, severity: str,
                     message: str, triggered_by: str, db: AsyncSession):
    alert = Alert(
        patient_id   = patient_id,
        alert_type   = alert_type,
        severity     = severity,
        message      = message,
        triggered_by = triggered_by
    )
    db.add(alert)
    await db.commit()
    return alert


async def get_alerts(patient_id: int, db: AsyncSession):
    result = await db.execute(
        select(Alert)
        .where(Alert.patient_id == patient_id)
        .order_by(desc(Alert.timestamp))
        .limit(20)
    )
    return result.scalars().all()
