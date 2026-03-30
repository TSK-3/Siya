# routers/patients.py
"""
Patient CRUD API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app import crud, schemas
from app.baseline import create_initial_baseline
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get('/')
async def list_patients(db: AsyncSession = Depends(get_db)):
    """List all patients."""
    patients = await crud.get_all_patients(db)
    return [
        {
            "id": str(p.id),
            "name": p.name,
            "age": p.age,
            "bmi": p.bmi,
            "substance": p.substance,
            "severity": p.severity,
            "ciwa_score": p.ciwa_score,
            "cows_score": p.cows_score,
            "hours_since": p.hours_since,
            "doctor_phone": p.doctor_phone,
            "enrolled_at": p.enrolled_at.isoformat() if p.enrolled_at else None,
        }
        for p in patients
    ]


@router.get('/{patient_id}')
async def get_patient(patient_id: int, db: AsyncSession = Depends(get_db)):
    """Get a single patient by ID."""
    patient = await crud.get_patient(patient_id, db)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return {
        "id": str(patient.id),
        "name": patient.name,
        "age": patient.age,
        "bmi": patient.bmi,
        "substance": patient.substance,
        "severity": patient.severity,
        "ciwa_score": patient.ciwa_score,
        "cows_score": patient.cows_score,
        "hours_since": patient.hours_since,
        "doctor_phone": patient.doctor_phone,
        "enrolled_at": patient.enrolled_at.isoformat() if patient.enrolled_at else None,
    }


@router.post('/')
async def create_patient(data: schemas.PatientCreate, db: AsyncSession = Depends(get_db)):
    """Create a new patient and initialize their baseline."""
    patient = await crud.create_patient(data, db)
    
    # Create initial baseline from substance/severity priors
    baseline = await create_initial_baseline(patient, db)
    
    logger.info(f"Created patient {patient.name} (id={patient.id}) with baseline")
    return {
        "id": str(patient.id),
        "name": patient.name,
        "age": patient.age,
        "substance": patient.substance,
        "severity": patient.severity,
        "message": f"Patient {patient.name} enrolled successfully with initial baseline."
    }
