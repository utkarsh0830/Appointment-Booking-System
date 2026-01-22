from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from datetime import datetime

from .. import schemas, database, auth, crud
from ..websockets import manager
from ..utils import log_execution_time, time_slot_generator

router = APIRouter(prefix="/appointments", tags=["Appointments"])

@router.post("/", response_model=schemas.AppointmentResponse)
@log_execution_time  # Custom Decorator
async def create_appointment(
    appt: schemas.AppointmentCreate, 
    db: AsyncSession = Depends(database.get_db)
):
    # 1. Create in DB
    new_appt = await crud.create_appointment(db=db, appt=appt)
    
    # 2. WebSocket Broadcast
    await manager.broadcast(f"New appointment booked for User {appt.client_id} at {appt.start_time}")
    
    return new_appt

@router.get("/", response_model=List[schemas.AppointmentResponse])
async def get_appointments(
    start_date: Optional[datetime] = None,
    db: AsyncSession = Depends(database.get_db)
):
    return await crud.get_appointments(db=db, start_date=start_date)

@router.delete("/{appt_id}")
async def cancel_appointment(
    appt_id: int, 
    db: AsyncSession = Depends(database.get_db),
    api_key: str = Depends(auth.get_api_key) # Security Layer
):
    # 1. Fetch Appointment
    appt = await crud.get_appointment_by_id(db, appt_id)
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found")
        
    # 2. Cancel in DB
    await crud.cancel_appointment(db, appt)
    
    # 3. WebSocket Broadcast
    await manager.broadcast(f"Appointment {appt_id} was CANCELLED")
    
    return {"status": "cancelled"}

@router.get("/availability")
async def get_availability(date_str: str):
    """
    Demonstrates the GENERATOR usage.
    """
    day = datetime.fromisoformat(date_str)
    start_work = day.replace(hour=9, minute=0, second=0)
    end_work = day.replace(hour=17, minute=0, second=0)
    
    # Use generator from utils.py
    slots = list(time_slot_generator(start_work, end_work, 30))
    return {"available_slots": slots}