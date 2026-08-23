from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from app.schemas.user import UserResponse
from app.schemas.category import CategoryResponse
from app.schemas.comment import CommentResponse

class ComplaintBase(BaseModel):
    title: str = Field(..., min_length=5, max_length=200)
    description: str = Field(..., min_length=10)
    category_id: int
    priority: str = Field(default="Medium", pattern="^(Low|Medium|High|Critical)$")
    location_details: Optional[str] = None

class ComplaintCreate(ComplaintBase):
    pass

class ComplaintStatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(Submitted|Assigned|In Progress|Resolved|Rejected|Closed)$")
    resolution_notes: Optional[str] = None

class ComplaintAssignRequest(BaseModel):
    staff_id: int

class ComplaintHistoryResponse(BaseModel):
    id: int
    changed_by_user_id: int
    old_status: Optional[str] = None
    new_status: str
    action_description: str
    timestamp: datetime
    user: Optional[UserResponse] = None

    class Config:
        from_attributes = True

class ComplaintResponse(BaseModel):
    id: int
    ticket_number: str
    title: str
    description: str
    category_id: int
    priority: str
    status: str
    student_id: int
    assigned_staff_id: Optional[int] = None
    location_details: Optional[str] = None
    attachment_path: Optional[str] = None
    resolution_notes: Optional[str] = None
    resolved_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    student: Optional[UserResponse] = None
    assigned_staff: Optional[UserResponse] = None
    category: Optional[CategoryResponse] = None

    class Config:
        from_attributes = True

class ComplaintDetailResponse(ComplaintResponse):
    comments: List[CommentResponse] = []
    history: List[ComplaintHistoryResponse] = []
