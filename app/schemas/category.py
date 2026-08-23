from typing import Optional
from pydantic import BaseModel

class CategoryBase(BaseModel):
    name: str
    code: str
    description: Optional[str] = None
    default_department: Optional[str] = None

class CategoryCreate(CategoryBase):
    pass

class CategoryResponse(CategoryBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True
