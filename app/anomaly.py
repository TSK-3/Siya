# app/anomaly.py
"""
Anomaly detection using LSTM model + Z-score fallback.
Fetches recent readings, builds a 30-timestep window, runs through the ML model.
Falls back to Z-score scoring when insufficient history exists.
"""
import logging
import numpy as np
from sqlalchemy.ext.asyncio import AsyncSession
from app import crud
from app.ml_model import predict as lstm_predict, CLASSES

logger = logging.getLogger(__name__)

WINDOW_SIZE = 30  # LSTM expects 30 timesteps


async def score_reading(payload, baseline, db: AsyncSession = None):
    """
    Score a vital reading using the LSTM model.
    
    Falls back to Z-score when:
    - db session is not provided
    - fewer than 30 historical readings exist
    - LSTM model fails
    
    Returns:
        (anomaly_score: float 0-100, is_anomaly: bool)
    """
    # Try LSTM-based scoring first
    if db is not None:
        try:
            score, is_anomaly = await _lstm_score(payload, db)
            if score is not None:
                return score, is_anomaly
        except Exception as e:
            logger.error(f"LSTM scoring failed, falling back to Z-score: {e}")

    # Fallback: Z-score baseline comparison
    return _zscore_score(payload, baseline)


async def _lstm_score(payload, db: AsyncSession):
    """
    Build a 30-timestep sequence from historical readings + current payload,
    then run through the LSTM model.
    
    Returns:
        (score, is_anomaly) or (None, None) if insufficient data
    """
    # Fetch last 29 readings (we'll add the current one to make 30)
    recent_readings = await crud.get_readings(payload.patient_id, limit=WINDOW_SIZE - 1, db=db)

    if len(recent_readings) < WINDOW_SIZE - 1:
        logger.debug(
            f"Only {len(recent_readings)} readings available "
            f"(need {WINDOW_SIZE - 1}), falling back to Z-score"
        )
        return None, None

    # Build the sequence: oldest first → newest last
    # get_readings returns newest-first, so reverse
    readings_oldest_first = list(reversed(recent_readings))

    # Build the (30, 6) array: [hr, spo2, temp, tremor/gyro, sweat, bp]
    sequence = []
    for r in readings_oldest_first:
        sequence.append([
            float(r.hr),
            float(r.spo2),
            float(r.temperature),
            float(r.tremor),        # maps to 'gyro' in model
            float(r.sweat),
            float(r.bp),
        ])

    # Add the current payload as the latest timestep
    sequence.append([
        float(payload.hr),
        float(payload.spo2),
        float(payload.temperature),
        float(payload.tremor),
        float(payload.sweat),
        float(payload.bp),
    ])

    sequence_array = np.array(sequence, dtype=np.float32)
    assert sequence_array.shape == (WINDOW_SIZE, 6), \
        f"Expected ({WINDOW_SIZE}, 6), got {sequence_array.shape}"

    # Run LSTM prediction
    predicted_class, probabilities, class_name = lstm_predict(sequence_array)

    # Convert to anomaly score (0-100)
    # Class 0 = Normal, Classes 1-3 = anomalous
    # Score = (1 - P(Normal)) * 100, weighted by severity
    normal_prob = probabilities[0]
    anomaly_prob = 1.0 - normal_prob

    # Weight by severity: Overdose (3) > Withdrawal (2) > Intoxication (1)
    severity_weights = {0: 0, 1: 0.6, 2: 0.8, 3: 1.0}
    weighted_score = sum(
        probabilities[c] * severity_weights[c] for c in range(4)
    )
    score = float(min(weighted_score * 100, 100))

    # Anomaly threshold
    is_anomaly = predicted_class != 0 and score >= 40.0

    logger.info(
        f"LSTM: {class_name} (score={score:.1f}, "
        f"probs=[N:{probabilities[0]:.2f}, I:{probabilities[1]:.2f}, "
        f"W:{probabilities[2]:.2f}, O:{probabilities[3]:.2f}])"
    )

    return score, is_anomaly


def _zscore_score(payload, baseline):
    """
    Fallback Z-score scoring against patient baseline.
    Used when LSTM cannot run (insufficient data).
    """
    def zscore(val, mean, std):
        if std < 0.001:
            std = 0.001
        return abs(val - mean) / std

    hr_z     = zscore(payload.hr,          baseline.hr_mean,     baseline.hr_std)
    spo2_z   = zscore(payload.spo2,        baseline.spo2_mean,   baseline.spo2_std)
    temp_z   = zscore(payload.temperature, baseline.temp_mean,   baseline.temp_std)
    tremor_z = zscore(payload.tremor,      baseline.tremor_mean, baseline.tremor_std)

    weighted = (hr_z * 0.25 + spo2_z * 0.35 + temp_z * 0.20 + tremor_z * 0.20)
    score = float(min(weighted / 3.0 * 100, 100))
    is_anomaly = score >= 60.0

    logger.debug(f"Z-score fallback: score={score:.1f}, anomaly={is_anomaly}")
    return score, is_anomaly