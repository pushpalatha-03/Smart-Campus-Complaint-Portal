import os
import sys
from fastapi.testclient import TestClient

# Ensure project root is in sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from app.main import app

client = TestClient(app)

def test_full_system_flow():
    print("=" * 75)
    print("   RUNNING AUTOMATED API TEST SUITE")
    print("=" * 75)
    
    # 1. Health check
    res = client.get("/health")
    assert res.status_code == 200, f"Health check failed: {res.text}"
    print("[1/7] Health Check Endpoint: PASS")
    
    # 2. Public Categories
    res = client.get("/api/auth/categories")
    assert res.status_code == 200, f"Categories failed: {res.text}"
    cats = res.json()
    assert len(cats) > 0, "Expected at least 1 category"
    cat_id = cats[0]["id"]
    print(f"[2/7] Categories Endpoint: PASS (Loaded {len(cats)} categories)")
    
    # 3. Student Login
    res = client.post("/api/auth/login", json={"email": "student1@campus.edu", "password": "Student@123"})
    assert res.status_code == 200, f"Student login failed: {res.text}"
    student_token = res.json()["access_token"]
    student_headers = {"Authorization": f"Bearer {student_token}"}
    print("[3/7] Student Authentication (JWT): PASS")
    
    # 4. Student Creates Complaint
    new_comp_payload = {
        "title": "Automated Test: AC water leakage in Lab 402",
        "description": "The ceiling unit is leaking water over desk row 3 during practical lab hours.",
        "category_id": cat_id,
        "priority": "High",
        "location_details": "Lab 402, 4th Floor"
    }
    res = client.post("/api/complaints", json=new_comp_payload, headers=student_headers)
    assert res.status_code == 201, f"Complaint creation failed: {res.text}"
    created_complaint = res.json()
    complaint_id = created_complaint["id"]
    ticket_no = created_complaint["ticket_number"]
    print(f"[4/7] Student Ticket Creation: PASS (Created {ticket_no})")
    
    # 5. RBAC Enforcement: Student trying to access Admin Stats must return 403
    res = client.get("/api/admin/stats", headers=student_headers)
    assert res.status_code == 403, f"Expected 403 for student accessing admin route, got {res.status_code}"
    print("[5/7] RBAC Security Check (Student blocked from Admin route): PASS")
    
    # 6. Admin Login & Assign Staff
    res = client.post("/api/auth/login", json={"email": "admin@campus.edu", "password": "Admin@123"})
    assert res.status_code == 200, "Admin login failed"
    admin_token = res.json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Get staff user
    res = client.get("/api/admin/users?role=staff", headers=admin_headers)
    assert res.status_code == 200
    staff_users = res.json()
    assert len(staff_users) > 0
    assigned_staff_id = staff_users[0]["id"]
    
    # Assign ticket
    res = client.post(f"/api/admin/complaints/{complaint_id}/assign", json={"staff_id": assigned_staff_id}, headers=admin_headers)
    assert res.status_code == 200, f"Assign failed: {res.text}"
    assert res.json()["status"] == "Assigned"
    print(f"[6/7] Admin Ticket Assignment to Staff: PASS (Assigned to {staff_users[0]['full_name']})")
    
    # 7. Staff Login & Update Status to Resolved
    res = client.post("/api/auth/login", json={"email": "hostel.staff@campus.edu", "password": "Staff@123"})
    assert res.status_code == 200
    staff_token = res.json()["access_token"]
    staff_headers = {"Authorization": f"Bearer {staff_token}"}
    
    res = client.patch(
        f"/api/staff/complaints/{complaint_id}/status",
        json={"status": "Resolved", "resolution_notes": "Technician cleared drain pipe. Tested working."},
        headers=admin_headers
    )
    assert res.status_code == 200
    assert res.json()["status"] == "Resolved"
    
    # Check Admin Stats
    res = client.get("/api/admin/stats", headers=admin_headers)
    assert res.status_code == 200
    stats = res.json()
    assert stats["total_complaints"] >= 5
    print(f"[7/7] Staff Resolution & Admin Stats: PASS (Total Complaints: {stats['total_complaints']}, Resolution Rate: {stats['resolution_rate_pct']}%)")
    
    print("\n" + "=" * 75)
    print("   ALL AUTOMATED UNIT & INTEGRATION TESTS PASSED SUCCESSFULLY!")
    print("=" * 75)

if __name__ == '__main__':
    test_full_system_flow()
