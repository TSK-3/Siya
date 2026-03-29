from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base
 
class Patient(Base):
    __tablename__ = 'patients'
    id            = Column(Integer, primary_key=True)
    name          = Column(String, nullable=False)
    age           = Column(Integer)
    bmi           = Column(Float)
    substance     = Column(String)   # 'Opioid', 'Alcohol', 'Benzodiazepine'
    severity      = Column(String)   # 'Mild', 'Moderate', 'Severe'
    ciwa_score    = Column(Integer, default=0)
    cows_score    = Column(Integer, default=0)
    hours_since   = Column(Float, default=0)
    doctor_phone  = Column(String)   # who to call for this patient
    enrolled_at   = Column(DateTime, default=lambda: datetime.now(timezone.utc))
 
    vitals        = relationship('VitalReading', back_populates='patient')
    baseline      = relationship('PatientBaseline', back_populates='patient', uselist=False)
 
 
class VitalReading(Base):
    __tablename__ = 'vital_readings'
    id            = Column(Integer, primary_key=True)
    patient_id    = Column(Integer, ForeignKey('patients.id'))
    timestamp     = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    hr            = Column(Float)    # heart rate bpm
    spo2          = Column(Float)    # oxygen saturation %
    temperature   = Column(Float)    # degrees Celsius
    tremor        = Column(Float)    # 0–10 scale from accelerometer
    is_motion     = Column(Boolean, default=False)  # flagged by firmware
    anomaly_score = Column(Float, default=0.0)
    is_anomaly    = Column(Boolean, default=False)
 
    patient       = relationship('Patient', back_populates='vitals')
    bp = Column(Float, default=0.0)   # blood pressure mmHg systolic
    sweat = Column(Float, default=0.0)
 
 
class PatientBaseline(Base):
    __tablename__ = 'patient_baselines'
    id            = Column(Integer, primary_key=True)
    patient_id    = Column(Integer, ForeignKey('patients.id'), unique=True)
    hr_mean       = Column(Float)
    hr_std        = Column(Float)
    spo2_mean     = Column(Float)
    spo2_std      = Column(Float)
    temp_mean     = Column(Float)
    temp_std      = Column(Float)
    tremor_mean   = Column(Float)
    tremor_std    = Column(Float)
    n_readings    = Column(Integer, default=0)  # how many readings used
    is_stable     = Column(Boolean, default=False)  # enough data collected?
    updated_at    = Column(DateTime, default=lambda: datetime.now(timezone.utc))
 
    patient       = relationship('Patient', back_populates='baseline')
 
 
class Alert(Base):
    __tablename__ = 'alerts'
    id            = Column(Integer, primary_key=True)
    patient_id    = Column(Integer, ForeignKey('patients.id'))
    timestamp     = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    alert_type    = Column(String)   # 'sms', 'call'
    severity      = Column(String)   # 'warning', 'critical'
    message       = Column(String)
    triggered_by  = Column(String)   # 'hr', 'spo2', 'tremor', 'lstm'