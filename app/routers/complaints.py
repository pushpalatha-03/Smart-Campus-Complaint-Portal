import os
import shutil
import uuid
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_, desc
from app.core.deps import get_db, get_current_user, require_roles
from app.core.config import UPLOAD_DIR
from app.models.user import User
from app.models.category import Category
from app.models.complaint import Complaint
from app.models.history import ComplaintHistory
from app.models.notification import Notification
from app.schemas.complaint import ComplaintCreate, ComplaintResponse, ComplaintDetailResponse

router = APIRouter(prefix="/complaints", tags=["Complaints"])

def generate_ticket_number(db: Session) -> str:
    year = datetime.utcnow().year
    count = db.query(Complaint).count() + 1
    return f"CMP-{year}-{count:04d}"

@router.post("", response_model=ComplaintResponse, status_code=status.HTTP_201_CREATED)
def create_complaint(
    complaint_in: ComplaintCreate,
    current_user: User = Depends(require_roles(["student", "admin"])),
    db: Session = Depends(get_db)
):
    # Verify category exists
    category = db.query(Category).filter(Category.id == complaint_in.category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
        
    ticket_no = generate_ticket_number(db)
    
    complaint = Complaint(
        ticket_number=ticket_no,
        title=complaint_in.title,
        description=complaint_in.description,
        category_id=complaint_in.category_id,
        priority=complaint_in.priority,
        status="Submitted",
        student_id=current_user.id,
        location_details=complaint_in.location_details
    )
    db.add(complaint)
    db.commit()
    db.refresh(complaint)
    
    # Create History Log
    history = ComplaintHistory(
        complaint_id=complaint.id,
        changed_by_user_id=current_user.id,
        old_status=None,
        new_status="Submitted",
        action_description="Complaint submitted by student."
    )
    db.add(history)
    
    # Notify Admins
    admins = db.query(User).filter(User.role == "admin", User.is_active == True).all()
    for admin in admins:
        notif = Notification(
            user_id=admin.id,
            title="New Complaint Submitted",
            message=f"New ticket {ticket_no} ({complaint_in.priority}) submitted under {category.name}.",
            link_url=f"/complaint/{complaint.id}"
        )
        db.add(notif)
        
    db.commit()
    db.refresh(complaint)
    return complaint

@router.post("/{complaint_id}/attachment", response_model=ComplaintResponse)
def upload_complaint_attachment(
    complaint_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
        
    if current_user.role == "student" and complaint.student_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to edit this complaint")
        
    # Generate unique filename
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in [".jpg", ".jpeg", ".png", ".pdf", ".docx", ".txt"]:
        raise HTTPException(status_code=400, detail="Unsupported file format")
        
    filename = f"{complaint.ticket_number}_{uuid.uuid4().hex[:8]}{ext}"
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    complaint.attachment_path = f"/uploads/{filename}"
    db.commit()
    db.refresh(complaint)
    return complaint

@router.get("", response_model=List[ComplaintResponse])
def get_complaints(
    status: Optional[str] = None,
    priority: Optional[str] = None,
    category_id: Optional[int] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Complaint).options(
        joinedload(Complaint.student),
        joinedload(Complaint.assigned_staff),
        joinedload(Complaint.category)
    )
    
    # Role-based scoping
    if current_user.role == "student":
        query = query.filter(Complaint.student_id == current_user.id)
    elif current_user.role == "staff":
        query = query.filter(Complaint.assigned_staff_id == current_user.id)
    # admin sees all
    
    # Apply Filters
    if status and status != "All":
        query = query.filter(Complaint.status == status)
    if priority and priority != "All":
        query = query.filter(Complaint.priority == priority)
    if category_id:
        query = query.filter(Complaint.category_id == category_id)
    if search:
        s = f"%{search}%"
        query = query.filter(
            or_(
                Complaint.title.ilike(s),
                Complaint.ticket_number.ilike(s),
                Complaint.description.ilike(s),
                Complaint.location_details.ilike(s)
            )
        )
        
    return query.order_by(desc(Complaint.created_at)).all()

@router.get("/{complaint_id}", response_model=ComplaintDetailResponse)
def get_complaint_detail(
    complaint_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    complaint = db.query(Complaint).options(
        joinedload(Complaint.student),
        joinedload(Complaint.assigned_staff),
        joinedload(Complaint.category),
        joinedload(Complaint.comments),
        joinedload(Complaint.history)
    ).filter(Complaint.id == complaint_id).first()
    
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
        
    if current_user.role == "student" and complaint.student_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
        
    return complaint
