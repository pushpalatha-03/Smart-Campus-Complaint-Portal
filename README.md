# 🏛️ Smart Campus Complaint Portal

[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![MySQL](https://img.shields.io/badge/MySQL-4479A1?style=for-the-badge&logo=mysql&logoColor=white)](https://www.mysql.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
[![JWT](https://img.shields.io/badge/JWT-black?style=for-the-badge&logo=JSON%20web%20tokens)](https://jwt.io)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)

An enterprise-grade, full-stack campus grievance management system built with **Python**, **FastAPI**, **SQLAlchemy ORM**, **MySQL / SQLite relational databases**, and **JWT Role-Based Access Control (RBAC)**, served with a modern responsive web dashboard (HTML5 / Tailwind CSS / Vanilla JS) — **without Streamlit**.

---

## 🌟 Key Features & Functional Modules

### 🎓 1. Student Portal
- **Submit Complaints:** Create tickets with Category, Priority, Building/Room location, and photo/document file attachments (`.png`, `.jpg`, `.pdf`).
- **Live Status Stepper:** Visual tracking pipeline: `Submitted` $\rightarrow$ `Assigned` $\rightarrow$ `In Progress` $\rightarrow$ `Resolved`.
- **Audit Timeline:** Complete immutable history log of all status transitions and administrative actions.
- **Interactive Discussion Thread:** Live messaging with assigned department staff and administrators.

### 🛠️ 2. Staff Workflow Management
- **Assigned Queue:** Dedicated dashboard showing complaints assigned to specific personnel.
- **Workflow State Management:** Update ticket status (`In Progress`, `Resolved`, `Rejected`) with mandatory resolution notes.
- **Student Notifications:** Automatic alerts dispatched to students whenever progress is updated.

### 🏛️ 3. Admin Executive Operations
- **Analytics KPIs:** Live metrics for Total Grievances, In-Progress tickets, Resolution Rate %, and Average Turnaround Time.
- **Visual Breakdown:** Department/Category breakdown progress bars and Priority distribution matrix.
- **1-Click Staff Assignment:** Assign complaints to specific department technicians with automatic notifications.
- **1-Click CSV Export:** Export audit-ready complaint reports.

### 🔐 4. Security & Enterprise Architecture
- **JWT Authentication:** Cryptographically signed tokens with expiration and Bearer authorization.
- **Password Security:** Bcrypt one-way hashing with salt.
- **Role-Based Access Control (RBAC):** Route-level authorization enforcing distinct permissions for `student`, `staff`, and `admin`.
- **Dual-Database Support:** Seamless configuration for **MySQL** (via `pymysql`) with automatic fallback to **SQLite** for zero-setup local execution.
- **Swagger / OpenAPI Documentation:** Interactive live API explorer at `/docs`.

---

## 📁 Project Structure

```
smart_campus_portal/
├── app/
│   ├── core/
│   │   ├── config.py           # Database URL, JWT secrets, App settings
│   │   ├── security.py         # Passlib/Bcrypt hashing & JWT encode/decode
│   │   └── deps.py             # Database session & RBAC Role dependencies
│   ├── models/
│   │   ├── user.py             # User model (Student, Staff, Admin)
│   │   ├── category.py         # Complaint categories
│   │   ├── complaint.py        # Complaint tickets, priority, status, attachments
│   │   ├── comment.py          # Discussion comments
│   │   ├── history.py          # State transition audit log
│   │   └── notification.py     # In-app user notifications
│   ├── schemas/
│   │   ├── user.py             # Pydantic schemas for Auth & Users
│   │   ├── complaint.py        # Pydantic schemas for Complaints CRUD
│   │   ├── comment.py          # Discussion comment schemas
│   │   ├── category.py         # Category schemas
│   │   └── stats.py            # Admin KPI & analytics schemas
│   ├── routers/
│   │   ├── auth.py             # Register, Login, Me, Public categories
│   │   ├── complaints.py       # Create ticket, file upload, student history
│   │   ├── staff.py            # Assigned queue, status transitions, notes
│   │   ├── admin.py            # Analytics KPIs, staff assignment, export
│   │   ├── comments.py         # Ticket discussions & audit trails
│   │   └── notifications.py    # Unread notifications & read status
│   ├── static/
│   │   ├── css/style.css       # Custom styling & badge themes
│   │   └── js/app.js           # Client-side state, API calls, role views
│   ├── templates/
│   │   └── index.html          # Modern Single Page Application (Tailwind + Lucide)
│   └── main.py                 # FastAPI application factory & mount points
├── uploads/                    # Secure local directory for ticket attachments
├── .env.example                # Sample environment configuration
├── seed.py                     # Database seeder with realistic demo data
├── test_api.py                 # Automated unit & integration test suite
├── requirements.txt            # Python dependencies
└── README.md                   # Project documentation
```

---

## 🚀 Quick Start Guide

### 1. Install Dependencies
```bash
cd C:\Users\pushp\.gemini\antigravity\scratch\smart_campus_portal
pip install -r requirements.txt
```

### 2. Seed the Database
Populates realistic categories, demo users, sample complaints, and notifications:
```bash
python seed.py
```

### 3. Start the FastAPI Server
```bash
uvicorn app.main:app --reload --port 8000
```
Open **`http://localhost:8000`** in your browser!

---

## 🔑 Demo Login Credentials (1-Click Login available on UI)

| Role | Email | Password | Full Name & Department |
| :--- | :--- | :--- | :--- |
| **🎓 Student** | `student1@campus.edu` | `Student@123` | Rahul Sharma (CSE Dept) |
| **🛠️ Staff (Hostel)** | `hostel.staff@campus.edu` | `Staff@123` | Suresh Kumar (Hostel Affairs) |
| **🛠️ Staff (IT)** | `it.staff@campus.edu` | `Staff@123` | Anjali Verma (IT Infrastructure) |
| **🏛️ Admin** | `admin@campus.edu` | `Admin@123` | Dr. Vikram Malhotra (Dean's Office) |

---

## 📖 REST API Endpoints Overview

| Method | Endpoint | Description | Access |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register` | Register new student or staff account | Public |
| `POST` | `/api/auth/login` | Authenticate user & return JWT Bearer token | Public |
| `GET` | `/api/auth/me` | Fetch authenticated user profile | Authenticated |
| `POST` | `/api/complaints` | Submit new grievance ticket | Student / Admin |
| `POST` | `/api/complaints/{id}/attachment` | Upload photo/document attachment | Student / Admin |
| `GET` | `/api/complaints` | List complaints (Filtered by role, status, category) | Authenticated |
| `GET` | `/api/complaints/{id}` | Get ticket detail, comments & audit history | Authenticated |
| `GET` | `/api/staff/assigned` | List complaints assigned to logged-in staff | Staff / Admin |
| `PATCH` | `/api/staff/complaints/{id}/status` | Update ticket status & resolution notes | Staff / Admin |
| `GET` | `/api/admin/stats` | Executive KPI analytics & breakdown | Admin Only |
| `POST` | `/api/admin/complaints/{id}/assign` | Assign ticket to department staff member | Admin Only |
| `GET` | `/api/admin/export/csv` | Download complete complaints database as CSV | Admin Only |
| `GET` | `/api/notifications` | Fetch unread in-app user notifications | Authenticated |

*Interactive Swagger documentation is available at **`http://localhost:8000/docs`**.*

---

## 💼 Resume & Interview Highlights

* **Backend Development & OOP:** Designed modular domain models using SQLAlchemy 2.0 with foreign keys, one-to-many relationships, and cascading deletes.
* **REST API Architecture:** Implemented RESTful endpoints with Pydantic v2 schemas for strict request/response data validation.
* **Authentication & RBAC:** Secured APIs with JWT Bearer tokens, Bcrypt password hashing, and custom FastAPI dependency injection decorators for role-based permissions.
* **Real-World Business Logic:** Built multi-stage grievance workflow transitions, audit logs, file attachments, and in-app notifications.
