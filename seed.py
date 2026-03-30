import asyncio
import os
import sys

# Add current dir to path to find app module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import AsyncSessionLocal, engine, Base
from app.models import Patient
from app.baseline import create_initial_baseline

async def seed():
    print("Creating tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    print("Seeding mock patients...")
    async with AsyncSessionLocal() as db:
        patients = [
            Patient(id=1, name="Ravi Kumar", age=28, bmi=24.1, substance="Opioid", severity="Severe"),
            Patient(id=2, name="Priya M.", age=31, bmi=21.5, substance="Alcohol", severity="Severe"),
            Patient(id=3, name="Arjun S.", age=34, bmi=26.2, substance="Benzodiazepine", severity="Moderate"),
        ]
        
        for p in patients:
            # Check if exists
            existing = await db.get(Patient, p.id)
            if not existing:
                db.add(p)
                await db.commit()
                await db.refresh(p)
                await create_initial_baseline(p, db)
                print(f"Seeded patient: {p.name} (ID: {p.id})")
            else:
                print(f"Patient {p.name} already exists (ID: {p.id})")

if __name__ == "__main__":
    asyncio.run(seed())
