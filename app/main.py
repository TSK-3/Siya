# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import vitals, patients, alerts
 
app = FastAPI(title='WithdrawWatch API', version='1.0.0')
 
# Allow the React frontend to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=['http://localhost:3000', 'https://your-vercel-app.vercel.app'],
    allow_methods=['*'],
    allow_headers=['*'],
)
 
@app.on_event('startup')
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
 
app.include_router(vitals.router,   prefix='/vitals',   tags=['Vitals'])
app.include_router(patients.router, prefix='/patients', tags=['Patients'])
app.include_router(alerts.router,   prefix='/alerts',   tags=['Alerts'])