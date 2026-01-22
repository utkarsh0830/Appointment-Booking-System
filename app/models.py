from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .database import Base

class UserRole(str, enum.Enum):
    CLIENT = "client"
    PROVIDER = "provider"

# Base User Class (OOP Abstraction)
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True)
    role = Column(String)  # Discriminator column

    __mapper_args__ = {
        "polymorphic_identity": "user",
        "polymorphic_on": role,
    }

# Derived Class: Client
class Client(User):
    __tablename__ = "clients"
    id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    phone_number = Column(String, nullable=True)

    __mapper_args__ = {"polymorphic_identity": UserRole.CLIENT.value}

# Derived Class: Service Provider
class ServiceProvider(User):
    __tablename__ = "providers"
    id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    specialty = Column(String)

    __mapper_args__ = {"polymorphic_identity": UserRole.PROVIDER.value}

class Appointment(Base):
    __tablename__ = "appointments"
    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("users.id"))
    provider_id = Column(Integer, ForeignKey("users.id"))
    start_time = Column(DateTime, index=True)
    duration_minutes = Column(Integer, default=30)
    status = Column(String, default="scheduled")  # scheduled, cancelled

    # Relationships
    client = relationship("User", foreign_keys=[client_id])
    provider = relationship("User", foreign_keys=[provider_id])