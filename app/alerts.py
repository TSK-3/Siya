# app/alerts.py
from twilio.rest import Client
from app.database import settings
from app import crud
from sqlalchemy.ext.asyncio import AsyncSession
import asyncio
from datetime import datetime, timezone, timedelta

twilio_client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)

# Cooldown: don't send more than 1 alert per patient per 5 minutes
last_alert_time = {}
COOLDOWN_MINUTES = 5


async def maybe_send_alert(patient, payload, score: float, db: AsyncSession):
    patient_id = patient.id
    now = datetime.now(timezone.utc)

    # Check cooldown
    last = last_alert_time.get(patient_id)
    if last and (now - last) < timedelta(minutes=COOLDOWN_MINUTES):
        return

    last_alert_time[patient_id] = now

    # Decide what triggered the alert
    triggered_by = 'lstm'
    if payload.hr > 130 or payload.hr < 45:
        triggered_by = 'hr'
    elif payload.spo2 < 92:
        triggered_by = 'spo2'
    elif payload.tremor > 7:
        triggered_by = 'tremor'

    severity  = 'critical' if score >= 75 else 'warning'
    to_number = patient.doctor_phone or settings.DOCTOR_PHONE

    msg = (
        f"Wristband ALERT — {patient.name}\n"
        f"Triggered by: {triggered_by.upper()}\n"
        f"HR: {payload.hr} bpm | SpO2: {payload.spo2}% | "
        f"Temp: {payload.temperature}°C | Tremor: {payload.tremor}/10\n"
        f"Anomaly score: {score:.0f}/100 ({severity.upper()})\n"
        f"Please check on this patient immediately."
    )

    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, lambda: _send_sms(to_number, msg))

    if severity == 'critical':
        await loop.run_in_executor(None, lambda: _make_call(to_number, patient.name, triggered_by))

    await crud.save_alert(patient_id, 'sms' if severity == 'warning' else 'call', severity, msg, triggered_by, db)


def _send_sms(to: str, body: str):
    twilio_client.messages.create(
        to=to,
        from_=settings.TWILIO_FROM_NUMBER,
        body=body
    )


def _make_call(to: str, name: str, reason: str):
    twilio_client.calls.create(
        to=to,
        from_=settings.TWILIO_FROM_NUMBER,
        twiml=f'<Response><Say>Emergency alert. Patient {name} has a critical {reason} reading. Please respond immediately.</Say></Response>'
    )