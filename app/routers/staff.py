from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from app.core.deps import get_db, require_roles
from app.models.user import User
from app.models.complaint import Complaint
from app.models.history import ComplaintHistory
from app.models.notification import Notification
from app.schemas.complaint import ComplaintResponse, ComplaintStatusUpdate

router = APIRouter(prefix="/staff", tags=["Staff Workflow"])

@router.get("/assigned", response_model=List[ComplaintResponse])
def get_staff_assigned_complaints(
    current_user: User = Depends(require_roles(["staff", "admin"])),
    db: Session = Depends(get_db)
):
    return db.query(Complaint).options(
        joinedload(Complaint.student),
        joinedload(Complaint.category)
    ).filter(Complaint.assigned_staff_id == current_user.id).order_by(Complaint.created_at.desc()).all()

@router.patch("/complaints/{complaint_id}/status", response_model=ComplaintResponse)
def update_complaint_status(
    complaint_id: int,
    status_in: ComplaintStatusUpdate,
    current_user: User = Depends(require_roles(["staff", "admin"])),
    db: Session = Depends(get_db)
):
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
        
    if current_user.role == "staff" and complaint.assigned_staff_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only update complaints assigned to you")
        
    old_status = complaint.status
    complaint.status = status_in.status
    
    if status_in.resolution_notes:
        complaint.resolution_notes = status_in.resolution_notes
        
    if status_in.status == "Resolved":
        complaint.resolved_at = datetime.utcnow()
        
    # Audit log entry
    history = ComplaintHistory(
        complaint_id=complaint.id,
        changed_by_user_id=current_user.id,
        old_status=old_status,
        new_status=status_in.status,
        action_description=f"Status updated from {old_status} to {status_in.status} by {current_user.full_name}."
    )
    db.add(history)
    
    # Notify Student
    notif = Notification(
        user_id=complaint.student_id,
        title=f"Ticket {complaint.ticket_number} Updated",
        message=f"Your complaint status is now '{status_in.status}'. Notes: {status_in.resolution_notes or 'In review'}",
        link_url=f"/complaint/{complaint.id}"
    )
    db.add(notif)
    
    db.commit()
    db.refresh(complaint)
    return complaint
