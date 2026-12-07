from sqlalchemy import Column, String, Text, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from app.database.base import Base

class User(Base):
    __tablename__ = "users"

    id = Column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    profile_picture = Column(Text)
    
    created_at = Column(
        DateTime, 
        nullable=False, 
        server_default=func.current_timestamp()
    )
    updated_at = Column(
        DateTime, 
        nullable=False, 
        server_default=func.current_timestamp()
    )