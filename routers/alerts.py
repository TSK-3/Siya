# routers/alerts.py
"""
Alert API endpoints — fetch alerts, manually trigger SMS/Call/Emergency via Twilio.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional
from app.database import get_db
from app import crud
from app.database import settings
import asyncio
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class ManualAlertRequest(BaseModel):
    patient_id: int
    message: Optional[str] = None


class EmergencyRequest(BaseModel):
    patient_id: int
    reason: Optional[str] = "Emergency button pressed"


@router.get('/{patient_id}')
async def get_alerts(patient_id: int, db: AsyncSession = Depends(get_db)):
    """Get alert history for a patient."""
    alerts = await crud.get_alerts(patient_id, db)
    return [
        {
            "id": str(a.id),
            "type": a.triggered_by or "manual",
            "message": a.message,
            "time": a.timestamp.strftime("%H:%M") if a.timestamp else "",
            "timestamp": a.timestamp.isoformat() if a.timestamp else None,
            "status": "resolved" if a.severity == "warning" else "new",
            "severity": "high" if a.severity == "critical" else "medium",
            "alert_type": a.alert_type,
        }
        for a in alerts
    ]


@router.post('/send-sms')
async def send_sms(req: ManualAlertRequest, db: AsyncSession = Depends(get_db)):
    """Manually send an SMS alert to the patient's doctor."""
    patient = await crud.get_patient(req.patient_id, db)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    to_number = patient.doctor_phone or settings.DOCTOR_PHONE
    message = req.message or (
        f"SIYA Alert — Manual SMS for {patient.name}.\n"
        f"A staff member has requested you check on this patient."
    )

    try:
        from app.alerts import _send_sms
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, lambda: _send_sms(to_number, message))

        # Save to DB
        await crud.save_alert(
            patient_id=req.patient_id,
            alert_type="sms",
            severity="warning",
            message=message,
            triggered_by="manual_sms",
            db=db
        )

        logger.info(f"Manual SMS sent to {to_number} for patient {patient.name}")
        return {"status": "sent", "to": to_number, "message": message}

    except Exception as e:
        logger.error(f"Failed to send SMS: {e}")
        raise HTTPException(status_code=500, detail=f"SMS failed: {str(e)}")


@router.post('/make-call')
async def make_call(req: ManualAlertRequest, db: AsyncSession = Depends(get_db)):
    """Manually trigger a Twilio call to the patient's doctor."""
    patient = await crud.get_patient(req.patient_id, db)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    to_number = patient.doctor_phone or settings.DOCTOR_PHONE

    try:
        from app.alerts import _make_call
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            lambda: _make_call(to_number, patient.name, "manual check-in")
        )

        await crud.save_alert(
            patient_id=req.patient_id,
            alert_type="call",
            severity="warning",
            message=f"Manual call placed for {patient.name}",
            triggered_by="manual_call",
            db=db
        )

        logger.info(f"Manual call placed to {to_number} for patient {patient.name}")
        return {"status": "called", "to": to_number}

    except Exception as e:
        logger.error(f"Failed to make call: {e}")
        raise HTTPException(status_code=500, detail=f"Call failed: {str(e)}")


@router.post('/emergency')
async def emergency_alert(req: EmergencyRequest, db: AsyncSession = Depends(get_db)):
    """
    Emergency protocol: immediately sends critical SMS + call,
    bypasses cooldown timers.
    """
    patient = await crud.get_patient(req.patient_id, db)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    to_number = patient.doctor_phone or settings.DOCTOR_PHONE
    message = (
        f"🚨 EMERGENCY — {patient.name}\n"
        f"Reason: {req.reason}\n"
        f"Immediate response required.\n"
        f"Room: N/A | Age: {patient.age}"
    )

    results = {"sms": "pending", "call": "pending"}

    try:
        from app.alerts import _send_sms, _make_call
        loop = asyncio.get_event_loop()

        # Send SMS
        try:
            await loop.run_in_executor(None, lambda: _send_sms(to_number, message))
            results["sms"] = "sent"
        except Exception as e:
            results["sms"] = f"failed: {str(e)}"
            logger.error(f"Emergency SMS failed: {e}")

        # Make call
        try:
            await loop.run_in_executor(
                None,
                lambda: _make_call(to_number, patient.name, req.reason)
            )
            results["call"] = "placed"
        except Exception as e:
            results["call"] = f"failed: {str(e)}"
            logger.error(f"Emergency call failed: {e}")

        # Save alert to DB
        await crud.save_alert(
            patient_id=req.patient_id,
            alert_type="emergency",
            severity="critical",
            message=message,
            triggered_by="emergency_button",
            db=db
        )

        logger.info(f"Emergency alert triggered for {patient.name}")
        return {"status": "emergency_triggered", "results": results, "to": to_number}

    except Exception as e:
        logger.error(f"Emergency alert failed: {e}")
        raise HTTPException(status_code=500, detail=f"Emergency alert failed: {str(e)}")
