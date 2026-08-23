from typing import List, Dict, Any
from pydantic import BaseModel

class AdminDashboardStats(BaseModel):
    total_complaints: int
    submitted_count: int
    in_progress_count: int
    resolved_count: int
    rejected_count: int
    resolution_rate_pct: float
    total_students: int
    total_staff: int
    category_breakdown: List[Dict[str, Any]]
    priority_breakdown: List[Dict[str, Any]]
    avg_resolution_hours: float
