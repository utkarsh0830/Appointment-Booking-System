from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Optional, List
from datetime import datetime
from . import models, schemas

# --- User Operations ---

async def create_user(db: AsyncSession, user: schemas.UserCreate):
    # Determine which class to instantiate based on the role
    if user.role == models.UserRole.CLIENT:
        db_user = models.Client(
            username=user.username, 
            email=user.email, 
            role=user.role,
            phone_number=user.phone_number
        )
    else:
        db_user = models.ServiceProvider(
            username=user.username, 
            email=user.email, 
            role=user.role,
            specialty=user.specialty
        )
    
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

async def get_user_by_username(db: AsyncSession, username: str):
    result = await db.execute(select(models.User).filter(models.User.username == username))
    return result.scalars().first()

# --- Appointment Operations ---

async def create_appointment(db: AsyncSession, appt: schemas.AppointmentCreate):
    new_appt = models.Appointment(
        client_id=appt.client_id,
        provider_id=appt.provider_id,
        start_time=appt.start_time,
        duration_minutes=appt.duration_minutes,
        status="scheduled"
    )
    db.add(new_appt)
    await db.commit()
    await db.refresh(new_appt)
    return new_appt

async def get_appointments(
    db: AsyncSession, 
    start_date: Optional[datetime] = None
) -> List[models.Appointment]:
    query = select(models.Appointment)
    
    if start_date:
        query = query.filter(models.Appointment.start_time >= start_date)
        
    result = await db.execute(query)
    return result.scalars().all()

async def get_appointment_by_id(db: AsyncSession, appt_id: int):
    query = select(models.Appointment).where(models.Appointment.id == appt_id)
    result = await db.execute(query)
    return result.scalar_one_or_none()

async def cancel_appointment(db: AsyncSession, appt: models.Appointment):
    appt.status = "cancelled"
    await db.commit()
    await db.refresh(appt)
    return appt