from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from app.schemas.user import UserResponse

class CommentBase(BaseModel):
    message: str
    is_internal: bool = False

class CommentCreate(CommentBase):
    pass

class CommentResponse(CommentBase):
    id: int
    complaint_id: int
    user_id: int
    created_at: datetime
    user: Optional[UserResponse] = None

    class Config:
        from_attributes = True
