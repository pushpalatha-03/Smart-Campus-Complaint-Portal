from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.deps import get_db, get_current_user
from app.models.user import User
from app.models.complaint import Complaint
from app.models.comment import Comment
from app.models.notification import Notification
from app.schemas.comment import CommentCreate, CommentResponse

router = APIRouter(prefix="/complaints/{complaint_id}/comments", tags=["Comments & Discussions"])

@router.get("", response_model=List[CommentResponse])
def get_comments(
    complaint_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
        
    if current_user.role == "student" and complaint.student_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
        
    query = db.query(Comment).filter(Comment.complaint_id == complaint_id)
    if current_user.role == "student":
        query = query.filter(Comment.is_internal == False) # Students don't see internal staff notes
        
    return query.order_by(Comment.created_at.asc()).all()

@router.post("", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
def add_comment(
    complaint_id: int,
    comment_in: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
        
    if current_user.role == "student" and complaint.student_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
        
    comment = Comment(
        complaint_id=complaint_id,
        user_id=current_user.id,
        message=comment_in.message,
        is_internal=comment_in.is_internal if current_user.role in ["staff", "admin"] else False
    )
    db.add(comment)
    
    # Notify the other party
    if current_user.id == complaint.student_id and complaint.assigned_staff_id:
        # Student replied -> Notify staff
        notif = Notification(
            user_id=complaint.assigned_staff_id,
            title="New Student Comment",
            message=f"Student {current_user.full_name} commented on {complaint.ticket_number}.",
            link_url=f"/complaint/{complaint.id}"
        )
        db.add(notif)
    elif current_user.id != complaint.student_id and not comment.is_internal:
        # Staff/Admin replied -> Notify student
        notif = Notification(
            user_id=complaint.student_id,
            title="New Response on Your Ticket",
            message=f"{current_user.full_name} ({current_user.role.title()}) responded to {complaint.ticket_number}.",
            link_url=f"/complaint/{complaint.id}"
        )
        db.add(notif)
        
    db.commit()
    db.refresh(comment)
    return comment
