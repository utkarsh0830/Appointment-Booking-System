from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional
from .models import UserRole

# Base Schemas
class UserBase(BaseModel):
    username: str
    email: str

class UserCreate(UserBase):
    role: UserRole
    # Optional fields based on role
    phone_number: Optional[str] = None
    specialty: Optional[str] = None

class AppointmentCreate(BaseModel):
    client_id: int
    provider_id: int
    start_time: datetime
    duration_minutes: int = 30

class AppointmentResponse(AppointmentCreate):
    id: int
    status: str
    
    model_config = ConfigDict(from_attributes=True)