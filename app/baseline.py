import numpy as np
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import Patient, PatientBaseline, VitalReading
from datetime import datetime, timezone
 
# Population-level priors derived from MIMIC-III distributions
# and CIWA/COWS clinical scale research
SUBSTANCE_PRIORS = {
    'Opioid':         {'hr': (88,  14), 'spo2': (96.5, 1.2), 'temp': (37.0, 0.4), 'tremor': (3.0, 1.2)},
    'Alcohol':        {'hr': (102, 18), 'spo2': (97.0, 0.8), 'temp': (37.6, 0.6), 'tremor': (4.2, 1.5)},
    'Benzodiazepine': {'hr': (90,  12), 'spo2': (97.2, 0.9), 'temp': (37.1, 0.3), 'tremor': (2.5, 1.0)},
}
 
SEVERITY_MULTIPLIER = {'Mild': 0.7, 'Moderate': 1.0, 'Severe': 1.4}
 
 
async def create_initial_baseline(patient: Patient, db: AsyncSession):
    prior = SUBSTANCE_PRIORS.get(patient.substance, SUBSTANCE_PRIORS['Opioid'])
    mult  = SEVERITY_MULTIPLIER.get(patient.severity, 1.0)
 
    # Adjust std by severity — severe withdrawal = wider expected range
    baseline = PatientBaseline(
        patient_id  = patient.id,
        hr_mean     = prior['hr'][0],
        hr_std      = prior['hr'][1] * mult,
        spo2_mean   = prior['spo2'][0],
        spo2_std    = prior['spo2'][1],
        temp_mean   = prior['temp'][0],
        temp_std    = prior['temp'][1] * mult,
        tremor_mean = prior['tremor'][0],
        tremor_std  = prior['tremor'][1] * mult,
        n_readings  = 0,
        is_stable   = False
    )
    db.add(baseline)
    await db.commit()
    return baseline

STABLE_WINDOW_HOURS = 2
MIN_READINGS_FOR_STABLE = 20   # ~20 readings over 2 hrs (1 per 6 min)
HR_STABILITY_THRESHOLD = 8     # max std dev to call it stable
TEMP_STABILITY_THRESHOLD = 0.3
 
 
async def try_update_baseline(patient_id: int, db: AsyncSession):
    """
    Called after every new vital reading.
    Checks if recent readings form a stable window.
    If yes, updates the baseline toward the patient's own values.
    """
    # Fetch last N readings for this patient
    result = await db.execute(
        select(VitalReading)
        .where(VitalReading.patient_id == patient_id)
        .where(VitalReading.is_motion == False)
        .order_by(VitalReading.timestamp.desc())
        .limit(60)   # look at last 60 clean readings
    )
    readings = result.scalars().all()
 
    if len(readings) < MIN_READINGS_FOR_STABLE:
        return   # not enough data yet
 
    hrs    = np.array([r.hr for r in readings])
    temps  = np.array([r.temperature for r in readings])
    spo2s  = np.array([r.spo2 for r in readings])
    tremors = np.array([r.tremor for r in readings])
 
    hr_std_recent   = np.std(hrs[:MIN_READINGS_FOR_STABLE])
    temp_std_recent = np.std(temps[:MIN_READINGS_FOR_STABLE])
 
    is_stable_window = (
        hr_std_recent   < HR_STABILITY_THRESHOLD and
        temp_std_recent < TEMP_STABILITY_THRESHOLD
    )
 
    # Fetch the existing baseline
    bl_result = await db.execute(
        select(PatientBaseline).where(PatientBaseline.patient_id == patient_id)
    )
    baseline = bl_result.scalar_one_or_none()
    if not baseline:
        return
 
    n = len(readings)
 
    if is_stable_window:
        # Weighted update: blend population prior with observed stable data
        # Weight shifts toward personal data as more readings accumulate
        alpha = min(0.8, n / 200)  # starts at 0, maxes at 0.8
 
        baseline.hr_mean     = (1 - alpha) * baseline.hr_mean     + alpha * float(np.mean(hrs))
        baseline.hr_std      = (1 - alpha) * baseline.hr_std      + alpha * float(np.std(hrs))
        baseline.spo2_mean   = (1 - alpha) * baseline.spo2_mean   + alpha * float(np.mean(spo2s))
        baseline.spo2_std    = (1 - alpha) * baseline.spo2_std    + alpha * float(np.std(spo2s))
        baseline.temp_mean   = (1 - alpha) * baseline.temp_mean   + alpha * float(np.mean(temps))
        baseline.temp_std    = (1 - alpha) * baseline.temp_std    + alpha * float(np.std(temps))
        baseline.tremor_mean = (1 - alpha) * baseline.tremor_mean + alpha * float(np.mean(tremors))
        baseline.tremor_std  = (1 - alpha) * baseline.tremor_std  + alpha * float(np.std(tremors))
        baseline.n_readings  = n
        baseline.is_stable   = True
        baseline.updated_at  = datetime.now(timezone.utc)
 
        await db.commit()
