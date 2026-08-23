import os
import sys
from datetime import datetime, timedelta

# Ensure project root is in sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from app.core.config import Base, engine, SessionLocal
from app.core.security import get_password_hash
from app.models.user import User
from app.models.category import Category
from app.models.complaint import Complaint
from app.models.comment import Comment
from app.models.history import ComplaintHistory
from app.models.notification import Notification

def seed_database():
    print("=" * 75)
    print("   SMART CAMPUS COMPLAINT PORTAL - DATABASE SEEDER")
    print("=" * 75)
    
    # Recreate tables cleanly
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("[1/5] Database schema created successfully.")
    
    db = SessionLocal()
    try:
        # 1. Seed Categories
        print("[2/5] Seeding grievance categories...")
        categories_data = [
            {"name": "Hostel & Mess Facilities", "code": "HOSTEL", "default_department": "Hostel Affairs", "description": "Room maintenance, hot water, cleanliness, mess food quality and dining issues."},
            {"name": "IT & Wi-Fi Network", "code": "IT_NETWORK", "default_department": "IT Infrastructure", "description": "Campus Wi-Fi, LAN port issues, portal login, lab computer hardware problems."},
            {"name": "Infrastructure & Electrical", "code": "INFRASTRUCTURE", "default_department": "Estate & Maintenance", "description": "Power outages, air conditioning, plumbing leaks, classroom furniture."},
            {"name": "Academic & Examinations", "code": "ACADEMIC", "default_department": "Academic Section", "description": "Grade card issues, hall ticket errors, timetable clashes, attendance queries."},
            {"name": "Transport & Campus Security", "code": "TRANSPORT", "default_department": "Security & Transport", "description": "Shuttle bus schedules, parking permits, ID card scanner gates."},
            {"name": "Library & Laboratory", "code": "LIBRARY", "default_department": "Library Services", "description": "Book availability, journal access, equipment calibration in labs."}
        ]
        
        categories = {}
        for c in categories_data:
            cat = Category(**c, is_active=True)
            db.add(cat)
            db.commit()
            db.refresh(cat)
            categories[c["code"]] = cat
            
        # 2. Seed Users
        print("[3/5] Seeding Demo Users (Admin, Staff, Students)...")
        users_data = [
            {"full_name": "Dr. Vikram Malhotra", "email": "admin@campus.edu", "password": "Admin@123", "role": "admin", "department": "Office of the Dean", "phone": "+91 9876500001"},
            {"full_name": "Suresh Kumar", "email": "hostel.staff@campus.edu", "password": "Staff@123", "role": "staff", "department": "Hostel Affairs", "phone": "+91 9876500002"},
            {"full_name": "Anjali Verma", "email": "it.staff@campus.edu", "password": "Staff@123", "role": "staff", "department": "IT Infrastructure", "phone": "+91 9876500003"},
            {"full_name": "Ramesh Patel", "email": "maint.staff@campus.edu", "password": "Staff@123", "role": "staff", "department": "Estate & Maintenance", "phone": "+91 9876500004"},
            {"full_name": "Rahul Sharma", "email": "student1@campus.edu", "password": "Student@123", "role": "student", "department": "Computer Science & Engineering", "phone": "+91 9876500005"},
            {"full_name": "Priya Patel", "email": "student2@campus.edu", "password": "Student@123", "role": "student", "department": "Electronics & Communication", "phone": "+91 9876500006"}
        ]
        
        users = {}
        for u in users_data:
            user = User(
                full_name=u["full_name"],
                email=u["email"].lower(),
                password_hash=get_password_hash(u["password"]),
                role=u["role"],
                department=u["department"],
                phone=u["phone"],
                is_active=True
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            users[u["email"]] = user
            
        # 3. Seed Realistic Complaints
        print("[4/5] Seeding realistic complaints, discussions, and audit timelines...")
        now = datetime.utcnow()
        
        complaints_data = [
            {
                "ticket_number": "CMP-2026-0001",
                "title": "Wi-Fi Router Connection Dropping in Hostel Block B Room 304",
                "description": "The 5GHz Wi-Fi signal repeatedly drops every 10 minutes during evening peak hours (7 PM - 11 PM), severely impacting assignment submissions.",
                "category_id": categories["IT_NETWORK"].id,
                "priority": "High",
                "status": "In Progress",
                "student_id": users["student1@campus.edu"].id,
                "assigned_staff_id": users["it.staff@campus.edu"].id,
                "location_details": "Hostel Block B, 3rd Floor, Room 304",
                "created_at": now - timedelta(days=2, hours=4),
                "comments": [
                    (users["student1@campus.edu"].id, "I have rebooted my laptop network adapter multiple times, but other roommates also face the exact same router drop.", now - timedelta(days=2, hours=2)),
                    (users["it.staff@campus.edu"].id, "Checked the access point switch logs. Replacing the 3rd-floor AP power-over-ethernet injector today at 4:30 PM.", now - timedelta(days=1, hours=1))
                ],
                "history": [
                    (users["student1@campus.edu"].id, None, "Submitted", "Ticket submitted by Rahul Sharma.", now - timedelta(days=2, hours=4)),
                    (users["admin@campus.edu"].id, "Submitted", "Assigned", "Assigned to Anjali Verma (IT Infrastructure).", now - timedelta(days=2, hours=3)),
                    (users["it.staff@campus.edu"].id, "Assigned", "In Progress", "Investigation underway on 3rd floor switchboard.", now - timedelta(days=1, hours=1))
                ]
            },
            {
                "ticket_number": "CMP-2026-0002",
                "title": "Water Heater Geyser Malfunction in Mess Block 1 Washroom",
                "description": "The primary geyser in Ground Floor washroom of Mess Block 1 is tripping the circuit breaker whenever turned on.",
                "category_id": categories["HOSTEL"].id,
                "priority": "Critical",
                "status": "Resolved",
                "student_id": users["student1@campus.edu"].id,
                "assigned_staff_id": users["hostel.staff@campus.edu"].id,
                "location_details": "Mess Block 1, Ground Floor Washroom",
                "created_at": now - timedelta(days=4),
                "resolved_at": now - timedelta(days=3, hours=10),
                "resolution_notes": "Electrician replaced the faulty heating coil and 32A MCB switch. Tested and operational.",
                "comments": [
                    (users["hostel.staff@campus.edu"].id, "Technician attended and repaired the MCB switch. Hot water supply restored.", now - timedelta(days=3, hours=10))
                ],
                "history": [
                    (users["student1@campus.edu"].id, None, "Submitted", "Ticket submitted by Rahul Sharma.", now - timedelta(days=4)),
                    (users["admin@campus.edu"].id, "Submitted", "Assigned", "Assigned to Suresh Kumar (Hostel Affairs).", now - timedelta(days=3, hours=22)),
                    (users["hostel.staff@campus.edu"].id, "Assigned", "Resolved", "Heating element replaced and verified safe.", now - timedelta(days=3, hours=10))
                ]
            },
            {
                "ticket_number": "CMP-2026-0003",
                "title": "Projector HDMI Display Flickering in Seminar Hall 3",
                "description": "The ceiling-mounted EPSON projector in Seminar Hall 3 flickers green during presentations and loses video sync intermittently.",
                "category_id": categories["INFRASTRUCTURE"].id,
                "priority": "Medium",
                "status": "Assigned",
                "student_id": users["student2@campus.edu"].id,
                "assigned_staff_id": users["maint.staff@campus.edu"].id,
                "location_details": "Academic Block A, Seminar Hall 3",
                "created_at": now - timedelta(days=1, hours=6),
                "comments": [],
                "history": [
                    (users["student2@campus.edu"].id, None, "Submitted", "Ticket submitted by Priya Patel.", now - timedelta(days=1, hours=6)),
                    (users["admin@campus.edu"].id, "Submitted", "Assigned", "Assigned to Ramesh Patel (Estate & Maintenance).", now - timedelta(days=1, hours=2))
                ]
            },
            {
                "ticket_number": "CMP-2026-0004",
                "title": "Hall Ticket Date-of-Birth Typo Correction for Mid-Semester Exam",
                "description": "My mid-semester exam hall ticket lists DOB as 12/04/2004 instead of 14/02/2004 as per official matriculation records.",
                "category_id": categories["ACADEMIC"].id,
                "priority": "High",
                "status": "Submitted",
                "student_id": users["student2@campus.edu"].id,
                "assigned_staff_id": None,
                "location_details": "Academic Registrar Section",
                "created_at": now - timedelta(hours=5),
                "comments": [],
                "history": [
                    (users["student2@campus.edu"].id, None, "Submitted", "Ticket submitted by Priya Patel.", now - timedelta(hours=5))
                ]
            }
        ]
        
        for cd in complaints_data:
            cm = Complaint(
                ticket_number=cd["ticket_number"],
                title=cd["title"],
                description=cd["description"],
                category_id=cd["category_id"],
                priority=cd["priority"],
                status=cd["status"],
                student_id=cd["student_id"],
                assigned_staff_id=cd.get("assigned_staff_id"),
                location_details=cd.get("location_details"),
                resolution_notes=cd.get("resolution_notes"),
                resolved_at=cd.get("resolved_at"),
                created_at=cd["created_at"],
                updated_at=cd["created_at"]
            )
            db.add(cm)
            db.commit()
            db.refresh(cm)
            
            # Add Comments
            for u_id, msg, dt in cd.get("comments", []):
                cmt = Comment(
                    complaint_id=cm.id,
                    user_id=u_id,
                    message=msg,
                    is_internal=False,
                    created_at=dt
                )
                db.add(cmt)
                
            # Add Audit History
            for u_id, o_s, n_s, act, dt in cd.get("history", []):
                hist = ComplaintHistory(
                    complaint_id=cm.id,
                    changed_by_user_id=u_id,
                    old_status=o_s,
                    new_status=n_s,
                    action_description=act,
                    timestamp=dt
                )
                db.add(hist)
                
            db.commit()
            
        # 4. Seed Notifications
        print("[5/5] Seeding notification stream...")
        notif1 = Notification(
            user_id=users["student1@campus.edu"].id,
            title="Ticket CMP-2026-0001 Updated",
            message="Anjali Verma updated status to 'In Progress'. Investigation underway.",
            is_read=False,
            created_at=now - timedelta(hours=3)
        )
        notif2 = Notification(
            user_id=users["it.staff@campus.edu"].id,
            title="New Assignment: CMP-2026-0001",
            message="You have been assigned to Wi-Fi issue in Hostel B Room 304.",
            is_read=True,
            created_at=now - timedelta(days=2, hours=3)
        )
        db.add_all([notif1, notif2])
        db.commit()
        
        print("\n" + "=" * 75)
        print("   SEEDING COMPLETED SUCCESSFULLY!")
        print("=" * 75)
        print("Demo Credentials for Testing:")
        print("  1. Student : student1@campus.edu / Student@123  (Rahul Sharma)")
        print("  2. Staff   : hostel.staff@campus.edu / Staff@123 (Suresh Kumar)")
        print("  3. Staff   : it.staff@campus.edu / Staff@123     (Anjali Verma)")
        print("  4. Admin   : admin@campus.edu / Admin@123        (Dr. Vikram Malhotra)")
        print("=" * 75 + "\n")
        
    finally:
        db.close()

if __name__ == '__main__':
    seed_database()
