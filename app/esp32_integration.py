"""
ESP32 Sensor Integration
Polls ESP32 /data endpoint and transforms data to VitalPayload format
"""
import httpx
import asyncio
import logging
from typing import Optional
from pydantic import BaseModel, Field
from app import schemas

logger = logging.getLogger(__name__)


class ESP32RawData(BaseModel):
    """Direct from ESP32 /data endpoint"""
    temp: float
    sweat: float
    roll: float
    pitch: float
    tremor: float
    hr: int
    hr_valid: bool
    spo2: int
    spo2_valid: bool
    ir_raw: int


async def fetch_esp32_data(esp32_url: str, timeout: int = 5) -> Optional[ESP32RawData]:
    """
    Poll ESP32 /data endpoint
    
    Args:
        esp32_url: Base URL of ESP32 (e.g., "http://192.168.4.1")
        timeout: Request timeout in seconds
    
    Returns:
        ESP32RawData if successful, None if failed
    """
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(f"{esp32_url}/data")
            response.raise_for_status()
            data = response.json()
            return ESP32RawData(**data)
    except httpx.RequestError as e:
        logger.error(f"ESP32 connection error: {type(e).__name__}: {e}")
        return None
    except httpx.HTTPStatusError as e:
        logger.error(f"ESP32 HTTP error ({e.status_code}): {e}")
        return None
    except ValueError as e:
        logger.error(f"ESP32 JSON parse error: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error fetching ESP32 data: {type(e).__name__}: {e}")
        return None


def transform_esp32_to_vital_payload(
    esp32_data: ESP32RawData,
    patient_id: int
) -> Optional[schemas.VitalPayload]:
    """
    Transform ESP32 raw data to VitalPayload format
    
    Maps:
    - temp -> temperature
    - hr -> heart rate (if valid)
    - spo2 -> oxygen saturation (if valid)
    - tremor -> tremor reading
    - sweat -> sweat level
    - Estimates BP from HR and SpO2
    - Uses roll/pitch to detect motion
    
    Args:
        esp32_data: Raw data from ESP32
        patient_id: Patient ID for this reading
    
    Returns:
        VitalPayload if valid data, None if invalid
    """
    # Check if sensors report valid data
    if not esp32_data.hr_valid or not esp32_data.spo2_valid:
        logger.warning(f"Invalid sensor readings: HR valid={esp32_data.hr_valid}, SpO2 valid={esp32_data.spo2_valid}")
        return None
    
    # Validate ranges before creating payload
    if not (20 <= esp32_data.hr <= 300):
        logger.warning(f"HR out of range: {esp32_data.hr}")
        return None
    
    if not (70 <= esp32_data.spo2 <= 100):
        logger.warning(f"SpO2 out of range: {esp32_data.spo2}")
        return None
    
    if not (30 <= esp32_data.temp <= 45):
        logger.warning(f"Temperature out of range: {esp32_data.temp}")
        return None
    
    # Estimate blood pressure using ESP32 formula
    # bp = 120 + (hr - 70) * 0.5 - (spo2 - 98) * 2
    bp = 120 + (esp32_data.hr - 70) * 0.5 - (esp32_data.spo2 - 98) * 2
    
    # Detect motion from gyroscope (roll/pitch beyond thresholds)
    # Large roll/pitch indicate user is not holding still
    is_motion = abs(esp32_data.roll) > 30 or abs(esp32_data.pitch) > 30
    
    try:
        payload = schemas.VitalPayload(
            patient_id=patient_id,
            hr=float(esp32_data.hr),
            spo2=float(esp32_data.spo2),
            temperature=esp32_data.temp,
            tremor=esp32_data.tremor,
            bp=bp,
            sweat=esp32_data.sweat,
            is_motion=is_motion
        )
        return payload
    except ValueError as e:
        logger.error(f"Error creating VitalPayload: {e}")
        return None
