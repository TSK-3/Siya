from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
 
class VitalPayload(BaseModel):
    patient_id:  int
    hr:          float = Field(..., ge=20,  le=300)
    spo2:        float = Field(..., ge=70,  le=100)
    temperature: float = Field(..., ge=30,  le=45)
    tremor:      float = Field(..., ge=0,   le=10)
    bp:          float = Field(default=0.0)
    sweat:       float = Field(default=0.0)
    is_motion:   bool  = Field(default=False)
 
class VitalResponse(BaseModel):
    id:           int
    patient_id:   int
    timestamp:    datetime
    hr:           float
    spo2:         float
    temperature:  float
    tremor:       float
    anomaly_score: float
    is_anomaly:   bool
    class Config: from_attributes = True
 
class PatientCreate(BaseModel):
    name:         str
    age:          int
    bmi:          float
    substance:    str
    severity:     str
    ciwa_score:   int = 0
    cows_score:   int = 0
    hours_since:  float = 0
    doctor_phone: str