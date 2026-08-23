import io
import csv
from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.deps import get_db, require_roles
from app.models.user import User
from app.models.category import Category
from app.models.complaint import Complaint
from app.models.history import ComplaintHistory
from app.models.notification import Notification
from app.schemas.user import UserResponse
from app.schemas.category import CategoryCreate, CategoryResponse
from app.schemas.complaint import ComplaintResponse, ComplaintAssignRequest
from app.schemas.stats import AdminDashboardStats

router = APIRouter(prefix="/admin", tags=["Admin & Analytics"])

@router.get("/stats", response_model=AdminDashboardStats)
def get_admin_dashboard_stats(
    current_user: User = Depends(require_roles(["admin"])),
    db: Session = Depends(get_db)
):
    total = db.query(Complaint).count()
    submitted = db.query(Complaint).filter(Complaint.status == "Submitted").count()
    in_progress = db.query(Complaint).filter(Complaint.status.in_(["Assigned", "In Progress"])).count()
    resolved = db.query(Complaint).filter(Complaint.status == "Resolved").count()
    rejected = db.query(Complaint).filter(Complaint.status == "Rejected").count()
    
    resolution_rate = round((resolved / total * 100), 1) if total > 0 else 0.0
    
    total_students = db.query(User).filter(User.role == "student").count()
    total_staff = db.query(User).filter(User.role == "staff").count()
    
    # Category Breakdown
    cat_counts = db.query(Category.name, func.count(Complaint.id)).outerjoin(Complaint).group_by(Category.id).all()
    category_breakdown = [{"category": name, "count": count} for name, count in cat_counts]
    
    # Priority Breakdown
    pri_counts = db.query(Complaint.priority, func.count(Complaint.id)).group_by(Complaint.priority).all()
    priority_breakdown = [{"priority": pri, "count": count} for pri, count in pri_counts]
    
    # Average resolution time in hours
    resolved_complaints = db.query(Complaint).filter(Complaint.status == "Resolved", Complaint.resolved_at.isnot(None)).all()
    avg_hours = 0.0
    if resolved_complaints:
        total_seconds = sum((c.resolved_at - c.created_at).total_seconds() for c in resolved_complaints)
        avg_hours = round((total_seconds / len(resolved_complaints)) / 3600.0, 1)
        
    return {
        "total_complaints": total,
        "submitted_count": submitted,
        "in_progress_count": in_progress,
        "resolved_count": resolved,
        "rejected_count": rejected,
        "resolution_rate_pct": resolution_rate,
        "total_students": total_students,
        "total_staff": total_staff,
        "category_breakdown": category_breakdown,
        "priority_breakdown": priority_breakdown,
        "avg_resolution_hours": avg_hours
    }

@router.post("/complaints/{complaint_id}/assign", response_model=ComplaintResponse)
def assign_complaint_to_staff(
    complaint_id: int,
    assign_in: ComplaintAssignRequest,
    current_user: User = Depends(require_roles(["admin"])),
    db: Session = Depends(get_db)
):
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
        
    staff = db.query(User).filter(User.id == assign_in.staff_id, User.role == "staff").first()
    if not staff:
        raise HTTPException(status_code=404, detail="Staff member not found")
        
    complaint.assigned_staff_id = staff.id
    if complaint.status == "Submitted":
        complaint.status = "Assigned"
        
    # Audit log
    history = ComplaintHistory(
        complaint_id=complaint.id,
        changed_by_user_id=current_user.id,
        old_status=complaint.status,
        new_status="Assigned",
        action_description=f"Complaint assigned to staff member {staff.full_name} ({staff.department or 'Campus Services'})."
    )
    db.add(history)
    
    # Notify Staff Member
    notif_staff = Notification(
        user_id=staff.id,
        title="New Complaint Assigned",
        message=f"You have been assigned ticket {complaint.ticket_number} ({complaint.priority} Priority).",
        link_url=f"/complaint/{complaint.id}"
    )
    db.add(notif_staff)
    
    # Notify Student
    notif_student = Notification(
        user_id=complaint.student_id,
        title="Staff Assigned to Your Complaint",
        message=f"Staff member {staff.full_name} has been assigned to your ticket {complaint.ticket_number}.",
        link_url=f"/complaint/{complaint.id}"
    )
    db.add(notif_student)
    
    db.commit()
    db.refresh(complaint)
    return complaint

@router.get("/users", response_model=List[UserResponse])
def list_users(
    role: str = "staff",
    current_user: User = Depends(require_roles(["admin"])),
    db: Session = Depends(get_db)
):
    return db.query(User).filter(User.role == role, User.is_active == True).all()

@router.post("/categories", response_model=CategoryResponse)
def create_category(
    cat_in: CategoryCreate,
    current_user: User = Depends(require_roles(["admin"])),
    db: Session = Depends(get_db)
):
    cat = Category(
        name=cat_in.name,
        code=cat_in.code.upper(),
        description=cat_in.description,
        default_department=cat_in.default_department,
        is_active=True
    )
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat

@router.get("/export/csv")
def export_complaints_csv(
    current_user: User = Depends(require_roles(["admin"])),
    db: Session = Depends(get_db)
):
    complaints = db.query(Complaint).all()
    output = io.StringIO()
    writer = csv.writer(output)
    
    writer.writerow([
        "Ticket Number", "Title", "Category", "Priority", "Status",
        "Student Name", "Student Email", "Assigned Staff", "Location", "Created At", "Resolved At"
    ])
    
    for c in complaints:
        writer.writerow([
            c.ticket_number,
            c.title,
            c.category.name if c.category else "N/A",
            c.priority,
            c.status,
            c.student.full_name if c.student else "N/A",
            c.student.email if c.student else "N/A",
            c.assigned_staff.full_name if c.assigned_staff else "Unassigned",
            c.location_details or "N/A",
            c.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            c.resolved_at.strftime("%Y-%m-%d %H:%M:%S") if c.resolved_at else "N/A"
        ])
        
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=campus_complaints_{datetime.utcnow().strftime('%Y%m%d')}.csv"}
    )
