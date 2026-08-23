from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.core.config import Base

class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)
    ticket_number = Column(String(50), unique=True, index=True, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    priority = Column(String(20), default="Medium", nullable=False) # Low, Medium, High, Critical
    status = Column(String(20), default="Submitted", nullable=False) # Submitted, Assigned, In Progress, Resolved, Rejected, Closed
    
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    assigned_staff_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    location_details = Column(String(200), nullable=True)
    attachment_path = Column(String(300), nullable=True)
    resolution_notes = Column(Text, nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    student = relationship("User", back_populates="complaints_submitted", foreign_keys=[student_id])
    assigned_staff = relationship("User", back_populates="complaints_assigned", foreign_keys=[assigned_staff_id])
    category = relationship("Category", back_populates="complaints")
    comments = relationship("Comment", back_populates="complaint", cascade="all, delete-orphan")
    history = relationship("ComplaintHistory", back_populates="complaint", cascade="all, delete-orphan")
