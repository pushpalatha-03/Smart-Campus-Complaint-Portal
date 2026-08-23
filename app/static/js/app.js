/**
 * Smart Campus Complaint Portal - Client-side Application
 */

const API_BASE = '/api';
let authToken = localStorage.getItem('campus_token');
let currentUser = JSON.parse(localStorage.getItem('campus_user') || 'null');
let categoriesList = [];
let staffList = [];
let currentComplaints = [];
let activeComplaintId = null;

// Initializer
document.addEventListener('DOMContentLoaded', async () => {
    lucide.createIcons();
    await loadCategories();
    
    if (authToken && currentUser) {
        showAppView();
    } else {
        showAuthView();
    }
});

// ----------------- AUTHENTICATION -----------------

function demoLogin(role) {
    let email = "student1@campus.edu";
    let password = "Student@123";
    
    if (role === 'staff') {
        email = "hostel.staff@campus.edu";
        password = "Staff@123";
    } else if (role === 'admin') {
        email = "admin@campus.edu";
        password = "Admin@123";
    }
    
    document.getElementById('login-email').value = email;
    document.getElementById('login-password').value = password;
    showToast(`Autofilled ${role.toUpperCase()} credentials. Click Sign In below!`, 'info');
}

async function handleLogin(e) {
    if (e) e.preventDefault();
    const email = document.getElementById('login-email').value;
    const password = document.getElementById('login-password').value;
    
    try {
        const res = await fetch(`${API_BASE}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });
        
        const data = await res.json();
        if (!res.ok) {
            showToast(data.detail || 'Login failed', 'error');
            return;
        }
        
        authToken = data.access_token;
        currentUser = data.user;
        localStorage.setItem('campus_token', authToken);
        localStorage.setItem('campus_user', JSON.stringify(currentUser));
        
        showToast(`Welcome back, ${currentUser.full_name}!`, 'success');
        showAppView();
    } catch (err) {
        showToast('Network error during login', 'error');
    }
}

async function handleRegister(e) {
    if (e) e.preventDefault();
    const fullName = document.getElementById('reg-name').value;
    const email = document.getElementById('reg-email').value;
    const password = document.getElementById('reg-password').value;
    const role = document.getElementById('reg-role').value;
    const department = document.getElementById('reg-dept').value;
    const phone = document.getElementById('reg-phone').value;
    
    try {
        const res = await fetch(`${API_BASE}/auth/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                full_name: fullName,
                email,
                password,
                role,
                department,
                phone
            })
        });
        
        const data = await res.json();
        if (!res.ok) {
            showToast(data.detail || 'Registration failed', 'error');
            return;
        }
        
        showToast('Registration successful! Please sign in.', 'success');
        toggleAuthMode('login');
    } catch (err) {
        showToast('Network error during registration', 'error');
    }
}

function handleLogout() {
    authToken = null;
    currentUser = null;
    localStorage.removeItem('campus_token');
    localStorage.removeItem('campus_user');
    showAuthView();
    showToast('Logged out successfully', 'info');
}

// ----------------- VIEW SWITCHING -----------------

function showAuthView() {
    document.getElementById('auth-container').classList.remove('hidden');
    document.getElementById('app-container').classList.add('hidden');
}

async function showAppView() {
    document.getElementById('auth-container').classList.add('hidden');
    document.getElementById('app-container').classList.remove('hidden');
    
    // Set user header badge
    document.getElementById('nav-user-name').innerText = currentUser.full_name;
    document.getElementById('nav-user-role').innerText = currentUser.role.toUpperCase();
    document.getElementById('nav-user-role').className = `px-2 py-0.5 text-xs font-semibold rounded ${
        currentUser.role === 'admin' ? 'bg-purple-100 text-purple-800' :
        currentUser.role === 'staff' ? 'bg-amber-100 text-amber-800' : 'bg-blue-100 text-blue-800'
    }`;
    
    // Set navigation tabs based on role
    renderRoleNav();
    await loadNotifications();
    await loadComplaints();
    
    if (currentUser.role === 'admin') {
        await loadStaffList();
        await loadAdminStats();
    }
}

function renderRoleNav() {
    const nav = document.getElementById('role-nav-tabs');
    nav.innerHTML = '';
    
    let tabs = [];
    if (currentUser.role === 'student') {
        tabs = [
            { id: 'tab-complaints', label: 'My Complaints', icon: 'list' },
            { id: 'tab-new', label: 'Submit Complaint', icon: 'plus-circle' }
        ];
    } else if (currentUser.role === 'staff') {
        tabs = [
            { id: 'tab-assigned', label: 'Assigned Complaints', icon: 'clipboard-list' },
            { id: 'tab-all', label: 'Campus Overview', icon: 'globe' }
        ];
    } else if (currentUser.role === 'admin') {
        tabs = [
            { id: 'tab-admin-dashboard', label: 'Executive Analytics', icon: 'layout-dashboard' },
            { id: 'tab-all', label: 'Master Complaints', icon: 'database' },
            { id: 'tab-staff-mgmt', label: 'Staff Directory', icon: 'users' }
        ];
    }
    
    tabs.forEach((t, idx) => {
        const btn = document.createElement('button');
        btn.className = `flex items-center space-x-2 px-4 py-2 text-sm font-medium rounded-lg transition-colors ${
            idx === 0 ? 'bg-blue-600 text-white' : 'text-slate-600 hover:bg-slate-100'
        }`;
        btn.id = `nav-btn-${t.id}`;
        btn.innerHTML = `<i data-lucide="${t.icon}" class="w-4 h-4"></i><span>${t.label}</span>`;
        btn.onclick = () => switchTab(t.id);
        nav.appendChild(btn);
    });
    
    lucide.createIcons();
    switchTab(tabs[0].id);
}

function switchTab(tabId) {
    document.querySelectorAll('#role-nav-tabs button').forEach(b => {
        b.className = 'flex items-center space-x-2 px-4 py-2 text-sm font-medium rounded-lg transition-colors text-slate-600 hover:bg-slate-100';
    });
    const activeBtn = document.getElementById(`nav-btn-${tabId}`);
    if (activeBtn) {
        activeBtn.className = 'flex items-center space-x-2 px-4 py-2 text-sm font-medium rounded-lg transition-colors bg-blue-600 text-white';
    }
    
    // Hide all view panels
    document.getElementById('view-complaints-list').classList.add('hidden');
    document.getElementById('view-new-complaint').classList.add('hidden');
    document.getElementById('view-admin-dashboard').classList.add('hidden');
    document.getElementById('view-staff-directory').classList.add('hidden');
    
    if (tabId === 'tab-complaints' || tabId === 'tab-assigned' || tabId === 'tab-all') {
        document.getElementById('view-complaints-list').classList.remove('hidden');
        loadComplaints();
    } else if (tabId === 'tab-new') {
        document.getElementById('view-new-complaint').classList.remove('hidden');
    } else if (tabId === 'tab-admin-dashboard') {
        document.getElementById('view-admin-dashboard').classList.remove('hidden');
        loadAdminStats();
    } else if (tabId === 'tab-staff-mgmt') {
        document.getElementById('view-staff-directory').classList.remove('hidden');
        renderStaffDirectory();
    }
}

// ----------------- DATA LOADING -----------------

async function loadCategories() {
    try {
        const res = await fetch(`${API_BASE}/auth/categories`);
        categoriesList = await res.json();
        
        // Populate select elements
        const selects = ['filter-category', 'new-category'];
        selects.forEach(sId => {
            const el = document.getElementById(sId);
            if (!el) return;
            el.innerHTML = sId.startsWith('filter') ? '<option value="">All Categories</option>' : '<option value="">Select Category</option>';
            categoriesList.forEach(c => {
                const opt = document.createElement('option');
                opt.value = c.id;
                opt.textContent = c.name;
                el.appendChild(opt);
            });
        });
    } catch (err) {
        console.error('Failed to load categories', err);
    }
}

async function loadStaffList() {
    try {
        const res = await fetch(`${API_BASE}/admin/users?role=staff`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        if (res.ok) {
            staffList = await res.json();
            const staffSelect = document.getElementById('assign-staff-select');
            if (staffSelect) {
                staffSelect.innerHTML = '<option value="">Choose Staff Member</option>';
                staffList.forEach(s => {
                    const opt = document.createElement('option');
                    opt.value = s.id;
                    opt.textContent = `${s.full_name} (${s.department || 'Campus Services'})`;
                    staffSelect.appendChild(opt);
                });
            }
        }
    } catch (err) {
        console.error('Failed to load staff', err);
    }
}

async function loadComplaints() {
    const status = document.getElementById('filter-status').value;
    const priority = document.getElementById('filter-priority').value;
    const categoryId = document.getElementById('filter-category').value;
    const search = document.getElementById('filter-search').value;
    
    let url = `${API_BASE}/complaints?`;
    if (status) url += `status=${status}&`;
    if (priority) url += `priority=${priority}&`;
    if (categoryId) url += `category_id=${categoryId}&`;
    if (search) url += `search=${encodeURIComponent(search)}&`;
    
    try {
        const res = await fetch(url, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        if (!res.ok) throw new Error('Failed to fetch');
        
        currentComplaints = await res.json();
        renderComplaintsTable(currentComplaints);
    } catch (err) {
        showToast('Error fetching complaints list', 'error');
    }
}

function renderComplaintsTable(complaints) {
    const tbody = document.getElementById('complaints-table-body');
    const emptyState = document.getElementById('complaints-empty-state');
    
    tbody.innerHTML = '';
    if (!complaints || complaints.length === 0) {
        emptyState.classList.remove('hidden');
        return;
    }
    emptyState.classList.add('hidden');
    
    complaints.forEach(c => {
        const tr = document.createElement('tr');
        tr.className = 'hover:bg-slate-50 transition-colors border-b border-slate-100 cursor-pointer';
        tr.onclick = () => openComplaintModal(c.id);
        
        const priorityClass = `badge-${c.priority.toLowerCase()}`;
        const statusKey = c.status.toLowerCase().replace(/\s+/g, '');
        const statusClass = `badge-${statusKey}`;
        
        const dateStr = new Date(c.created_at).toLocaleDateString('en-US', {
            month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit'
        });
        
        tr.innerHTML = `
            <td class="px-4 py-3 text-xs font-mono font-bold text-blue-600">${c.ticket_number}</td>
            <td class="px-4 py-3">
                <div class="text-sm font-semibold text-slate-800">${c.title}</div>
                <div class="text-xs text-slate-500">${c.category ? c.category.name : 'General'} • ${c.location_details || 'Campus'}</div>
            </td>
            <td class="px-4 py-3">
                <span class="px-2.5 py-1 text-xs font-semibold rounded-full ${priorityClass}">${c.priority}</span>
            </td>
            <td class="px-4 py-3">
                <span class="px-2.5 py-1 text-xs font-semibold rounded-full ${statusClass}">${c.status}</span>
            </td>
            <td class="px-4 py-3 text-xs text-slate-600">
                ${c.assigned_staff ? `<span class="font-medium">${c.assigned_staff.full_name}</span>` : '<span class="text-slate-400 italic">Unassigned</span>'}
            </td>
            <td class="px-4 py-3 text-xs text-slate-500">${dateStr}</td>
            <td class="px-4 py-3 text-right">
                <button class="p-1.5 text-slate-400 hover:text-blue-600 hover:bg-blue-50 rounded-lg">
                    <i data-lucide="chevron-right" class="w-4 h-4"></i>
                </button>
            </td>
        `;
        tbody.appendChild(tr);
    });
    lucide.createIcons();
}

// ----------------- SUBMIT COMPLAINT -----------------

async function handleCreateComplaint(e) {
    e.preventDefault();
    const title = document.getElementById('new-title').value;
    const categoryId = parseInt(document.getElementById('new-category').value);
    const priority = document.getElementById('new-priority').value;
    const location = document.getElementById('new-location').value;
    const description = document.getElementById('new-description').value;
    const fileInput = document.getElementById('new-attachment');
    
    if (!categoryId) {
        showToast('Please select a category', 'error');
        return;
    }
    
    try {
        // Step 1: Create ticket
        const res = await fetch(`${API_BASE}/complaints`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({
                title,
                category_id: categoryId,
                priority,
                location_details: location,
                description
            })
        });
        
        const complaint = await res.json();
        if (!res.ok) {
            showToast(complaint.detail || 'Failed to submit complaint', 'error');
            return;
        }
        
        // Step 2: Upload attachment if present
        if (fileInput.files.length > 0) {
            const formData = new FormData();
            formData.append('file', fileInput.files[0]);
            
            await fetch(`${API_BASE}/complaints/${complaint.id}/attachment`, {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${authToken}` },
                body: formData
            });
        }
        
        showToast(`Complaint ${complaint.ticket_number} created successfully!`, 'success');
        document.getElementById('form-new-complaint').reset();
        switchTab('tab-complaints');
    } catch (err) {
        showToast('Error submitting complaint', 'error');
    }
}

// ----------------- TICKET DETAIL MODAL -----------------

async function openComplaintModal(complaintId) {
    activeComplaintId = complaintId;
    try {
        const res = await fetch(`${API_BASE}/complaints/${complaintId}`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        if (!res.ok) throw new Error('Failed to load detail');
        const c = await res.json();
        
        // Populate modal fields
        document.getElementById('modal-ticket-no').innerText = c.ticket_number;
        document.getElementById('modal-title').innerText = c.title;
        document.getElementById('modal-desc').innerText = c.description;
        document.getElementById('modal-category').innerText = c.category ? c.category.name : 'General';
        document.getElementById('modal-location').innerText = c.location_details || 'Campus Grounds';
        document.getElementById('modal-student-name').innerText = c.student ? c.student.full_name : 'Unknown';
        document.getElementById('modal-student-email').innerText = c.student ? c.student.email : '';
        document.getElementById('modal-staff-name').innerText = c.assigned_staff ? c.assigned_staff.full_name : 'Unassigned';
        
        // Priority & Status badges
        const priBadge = document.getElementById('modal-priority-badge');
        priBadge.innerText = c.priority;
        priBadge.className = `px-3 py-1 text-xs font-semibold rounded-full badge-${c.priority.toLowerCase()}`;
        
        const statusBadge = document.getElementById('modal-status-badge');
        statusBadge.innerText = c.status;
        const statusKey = c.status.toLowerCase().replace(/\s+/g, '');
        statusBadge.className = `px-3 py-1 text-xs font-semibold rounded-full badge-${statusKey}`;
        
        // Progress Stepper
        renderStatusStepper(c.status);
        
        // Attachment section
        const attachContainer = document.getElementById('modal-attachment-section');
        if (c.attachment_path) {
            attachContainer.classList.remove('hidden');
            const link = document.getElementById('modal-attachment-link');
            link.href = c.attachment_path;
            link.innerText = c.attachment_path.split('/').pop();
        } else {
            attachContainer.classList.add('hidden');
        }
        
        // Render Audit Timeline
        renderAuditHistory(c.history);
        
        // Render Comments Thread
        renderComments(c.comments);
        
        // Action Bar for Staff / Admin
        renderActionBar(c);
        
        document.getElementById('complaint-detail-modal').classList.remove('hidden');
        lucide.createIcons();
    } catch (err) {
        showToast('Error opening ticket details', 'error');
    }
}

function renderStatusStepper(status) {
    const steps = ['Submitted', 'Assigned', 'In Progress', 'Resolved'];
    const idx = steps.indexOf(status);
    
    steps.forEach((step, i) => {
        const dot = document.getElementById(`step-dot-${i}`);
        const label = document.getElementById(`step-label-${i}`);
        if (!dot || !label) return;
        
        if (i <= idx || (status === 'Resolved' && i === 3)) {
            dot.className = 'w-8 h-8 rounded-full bg-blue-600 text-white flex items-center justify-center font-bold text-xs shadow';
            label.className = 'text-xs font-semibold text-blue-700 mt-1';
        } else {
            dot.className = 'w-8 h-8 rounded-full bg-slate-200 text-slate-500 flex items-center justify-center font-bold text-xs';
            label.className = 'text-xs font-medium text-slate-400 mt-1';
        }
    });
}

function renderAuditHistory(history) {
    const container = document.getElementById('modal-timeline-container');
    container.innerHTML = '';
    
    if (!history || history.length === 0) {
        container.innerHTML = '<div class="text-xs text-slate-400 italic">No history records yet.</div>';
        return;
    }
    
    history.forEach(h => {
        const dateStr = new Date(h.timestamp).toLocaleString('en-US', {
            month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit'
        });
        const div = document.createElement('div');
        div.className = 'relative pl-6 pb-4 border-l-2 border-slate-200 last:border-transparent';
        div.innerHTML = `
            <div class="absolute -left-1.5 top-0 w-3 h-3 rounded-full bg-blue-500 ring-4 ring-white"></div>
            <div class="text-xs font-semibold text-slate-800">${h.action_description}</div>
            <div class="text-[11px] text-slate-400 mt-0.5">${dateStr}</div>
        `;
        container.appendChild(div);
    });
}

function renderComments(comments) {
    const list = document.getElementById('modal-comments-list');
    list.innerHTML = '';
    
    if (!comments || comments.length === 0) {
        list.innerHTML = '<div class="text-xs text-slate-400 italic py-2 text-center">No discussion messages yet. Start the conversation!</div>';
        return;
    }
    
    comments.forEach(cm => {
        const isMe = cm.user_id === currentUser.id;
        const div = document.createElement('div');
        div.className = `flex flex-col ${isMe ? 'items-end' : 'items-start'} mb-3`;
        
        const roleColor = cm.user?.role === 'admin' ? 'text-purple-600' : cm.user?.role === 'staff' ? 'text-amber-600' : 'text-blue-600';
        const timeStr = new Date(cm.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        
        div.innerHTML = `
            <div class="text-[11px] font-semibold text-slate-500 mb-1">
                ${cm.user ? cm.user.full_name : 'User'} <span class="${roleColor} font-bold">(${cm.user?.role?.toUpperCase() || ''})</span> • ${timeStr}
            </div>
            <div class="max-w-[85%] px-3.5 py-2.5 rounded-2xl text-xs ${
                isMe ? 'bg-blue-600 text-white rounded-br-none' : 'bg-slate-100 text-slate-800 rounded-bl-none'
            }">
                ${cm.message}
            </div>
        `;
        list.appendChild(div);
    });
    list.scrollTop = list.scrollHeight;
}

function renderActionBar(complaint) {
    const container = document.getElementById('modal-action-bar');
    container.innerHTML = '';
    
    if (currentUser.role === 'admin') {
        const assignBtn = document.createElement('button');
        assignBtn.className = 'px-3.5 py-2 text-xs font-semibold rounded-lg bg-purple-600 text-white hover:bg-purple-700 transition flex items-center space-x-1.5';
        assignBtn.innerHTML = '<i data-lucide="user-check" class="w-4 h-4"></i><span>Assign Staff</span>';
        assignBtn.onclick = () => openAssignModal(complaint.id);
        container.appendChild(assignBtn);
    }
    
    if (currentUser.role === 'staff' || currentUser.role === 'admin') {
        const statusBtn = document.createElement('button');
        statusBtn.className = 'px-3.5 py-2 text-xs font-semibold rounded-lg bg-blue-600 text-white hover:bg-blue-700 transition flex items-center space-x-1.5';
        statusBtn.innerHTML = '<i data-lucide="edit-3" class="w-4 h-4"></i><span>Update Progress</span>';
        statusBtn.onclick = () => openStatusModal(complaint.id, complaint.status);
        container.appendChild(statusBtn);
    }
}

async function handleAddComment(e) {
    e.preventDefault();
    const input = document.getElementById('comment-input');
    const msg = input.value.trim();
    if (!msg || !activeComplaintId) return;
    
    try {
        const res = await fetch(`${API_BASE}/complaints/${activeComplaintId}/comments`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({ message: msg, is_internal: false })
        });
        if (res.ok) {
            input.value = '';
            // Refresh modal
            await openComplaintModal(activeComplaintId);
        }
    } catch (err) {
        showToast('Failed to post comment', 'error');
    }
}

// ----------------- ASSIGN STAFF & UPDATE STATUS -----------------

function openAssignModal(complaintId) {
    activeComplaintId = complaintId;
    document.getElementById('assign-modal').classList.remove('hidden');
}

async function submitAssignStaff() {
    const staffId = parseInt(document.getElementById('assign-staff-select').value);
    if (!staffId) {
        showToast('Please select a staff member', 'error');
        return;
    }
    try {
        const res = await fetch(`${API_BASE}/admin/complaints/${activeComplaintId}/assign`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({ staff_id: staffId })
        });
        if (res.ok) {
            showToast('Staff assigned successfully!', 'success');
            document.getElementById('assign-modal').classList.add('hidden');
            await openComplaintModal(activeComplaintId);
            await loadComplaints();
        }
    } catch (err) {
        showToast('Failed to assign staff', 'error');
    }
}

function openStatusModal(complaintId, currentStatus) {
    activeComplaintId = complaintId;
    document.getElementById('status-select').value = currentStatus;
    document.getElementById('status-modal').classList.remove('hidden');
}

async function submitStatusUpdate() {
    const newStatus = document.getElementById('status-select').value;
    const notes = document.getElementById('status-notes').value;
    
    try {
        const res = await fetch(`${API_BASE}/staff/complaints/${activeComplaintId}/status`, {
            method: 'PATCH',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({ status: newStatus, resolution_notes: notes })
        });
        if (res.ok) {
            showToast(`Status updated to ${newStatus}!`, 'success');
            document.getElementById('status-modal').classList.add('hidden');
            await openComplaintModal(activeComplaintId);
            await loadComplaints();
        }
    } catch (err) {
        showToast('Failed to update status', 'error');
    }
}

// ----------------- ADMIN ANALYTICS -----------------

async function loadAdminStats() {
    try {
        const res = await fetch(`${API_BASE}/admin/stats`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        if (!res.ok) return;
        const stats = await res.json();
        
        document.getElementById('stat-total').innerText = stats.total_complaints;
        document.getElementById('stat-in-progress').innerText = stats.in_progress_count;
        document.getElementById('stat-resolved').innerText = `${stats.resolution_rate_pct}%`;
        document.getElementById('stat-avg-hours').innerText = `${stats.avg_resolution_hours} hrs`;
        
        // Category Breakdown Bars
        const catContainer = document.getElementById('admin-cat-breakdown');
        catContainer.innerHTML = '';
        stats.category_breakdown.forEach(cat => {
            const pct = stats.total_complaints > 0 ? (cat.count / stats.total_complaints) * 100 : 0;
            const row = document.createElement('div');
            row.className = 'mb-3';
            row.innerHTML = `
                <div class="flex justify-between text-xs font-semibold text-slate-700 mb-1">
                    <span>${cat.category}</span>
                    <span>${cat.count} (${pct.toFixed(0)}%)</span>
                </div>
                <div class="w-full bg-slate-100 rounded-full h-2">
                    <div class="bg-blue-600 h-2 rounded-full" style="width: ${pct}%"></div>
                </div>
            `;
            catContainer.appendChild(row);
        });
        
        // Priority Breakdown
        const priContainer = document.getElementById('admin-pri-breakdown');
        priContainer.innerHTML = '';
        stats.priority_breakdown.forEach(p => {
            const priBadgeClass = `badge-${p.priority.toLowerCase()}`;
            const div = document.createElement('div');
            div.className = 'flex justify-between items-center py-2 border-b border-slate-100 text-xs';
            div.innerHTML = `
                <span class="px-2.5 py-1 rounded-full font-semibold ${priBadgeClass}">${p.priority}</span>
                <span class="font-bold text-slate-700">${p.count} Tickets</span>
            `;
            priContainer.appendChild(div);
        });
    } catch (err) {
        console.error('Failed to load stats', err);
    }
}

function renderStaffDirectory() {
    const list = document.getElementById('staff-directory-list');
    list.innerHTML = '';
    
    if (staffList.length === 0) {
        list.innerHTML = '<div class="text-xs text-slate-400 italic p-4">No staff members found.</div>';
        return;
    }
    
    staffList.forEach(s => {
        const div = document.createElement('div');
        div.className = 'flex items-center justify-between p-4 bg-white rounded-xl border border-slate-200 mb-3';
        div.innerHTML = `
            <div class="flex items-center space-x-3">
                <div class="w-10 h-10 rounded-full bg-amber-100 text-amber-700 flex items-center justify-center font-bold text-sm">
                    ${s.full_name.charAt(0)}
                </div>
                <div>
                    <div class="text-sm font-semibold text-slate-800">${s.full_name}</div>
                    <div class="text-xs text-slate-500">${s.email} • ${s.department || 'General Services'}</div>
                </div>
            </div>
            <span class="px-2.5 py-1 text-xs font-semibold bg-emerald-100 text-emerald-800 rounded-full">Active Staff</span>
        `;
        list.appendChild(div);
    });
}

function exportComplaintsCSV() {
    window.location.href = `${API_BASE}/admin/export/csv`;
}

// ----------------- NOTIFICATIONS -----------------

async function loadNotifications() {
    try {
        const res = await fetch(`${API_BASE}/notifications`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        if (!res.ok) return;
        const notifs = await res.json();
        
        const unreadCount = notifs.filter(n => !n.is_read).length;
        const badge = document.getElementById('notif-badge');
        if (unreadCount > 0) {
            badge.innerText = unreadCount;
            badge.classList.remove('hidden');
        } else {
            badge.classList.add('hidden');
        }
        
        const list = document.getElementById('notif-dropdown-list');
        list.innerHTML = '';
        if (notifs.length === 0) {
            list.innerHTML = '<div class="text-xs text-slate-400 p-4 text-center">No notifications</div>';
            return;
        }
        
        notifs.forEach(n => {
            const item = document.createElement('div');
            item.className = `p-3 border-b border-slate-100 hover:bg-slate-50 transition cursor-pointer ${n.is_read ? 'opacity-60' : 'bg-blue-50/40'}`;
            item.onclick = async () => {
                document.getElementById('notif-dropdown').classList.add('hidden');
                await fetch(`${API_BASE}/notifications/${n.id}/read`, {
                    method: 'PATCH',
                    headers: { 'Authorization': `Bearer ${authToken}` }
                });
                await loadNotifications();
                if (n.link_url && n.link_url.includes('/complaint/')) {
                    const cId = parseInt(n.link_url.split('/').pop());
                    openComplaintModal(cId);
                }
            };
            item.innerHTML = `
                <div class="text-xs font-semibold text-slate-800">${n.title}</div>
                <div class="text-[11px] text-slate-600 mt-0.5">${n.message}</div>
            `;
            list.appendChild(item);
        });
    } catch (err) {
        console.error('Failed to load notifications', err);
    }
}

function toggleNotifDropdown(e) {
    if (e) e.stopPropagation();
    document.getElementById('notif-dropdown').classList.toggle('hidden');
}

async function markAllNotificationsRead() {
    try {
        const res = await fetch(`${API_BASE}/notifications/read-all`, {
            method: 'PATCH',
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        if (res.ok) {
            await loadNotifications();
            showToast('All notifications marked as read', 'success');
            document.getElementById('notif-dropdown').classList.add('hidden');
        }
    } catch (err) {
        console.error('Failed to mark notifications read', err);
    }
}

// Global click-outside listener to close notification dropdown
document.addEventListener('click', (e) => {
    const dropdown = document.getElementById('notif-dropdown');
    const bellBtn = e.target.closest('button[onclick*="toggleNotifDropdown"]');
    if (dropdown && !dropdown.classList.contains('hidden') && !dropdown.contains(e.target) && !bellBtn) {
        dropdown.classList.add('hidden');
    }
});

// ----------------- UTILITIES -----------------

function toggleAuthMode(mode) {
    if (mode === 'register') {
        document.getElementById('login-box').classList.add('hidden');
        document.getElementById('register-box').classList.remove('hidden');
    } else {
        document.getElementById('login-box').classList.remove('hidden');
        document.getElementById('register-box').classList.add('hidden');
    }
}

function showToast(msg, type = 'info') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast-slide-in px-4 py-3 rounded-xl shadow-lg text-xs font-semibold flex items-center space-x-2 text-white mb-2 ${
        type === 'error' ? 'bg-rose-600' : type === 'success' ? 'bg-emerald-600' : 'bg-blue-600'
    }`;
    toast.innerHTML = `<span>${msg}</span>`;
    container.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity = '0';
        setTimeout(() => toast.remove(), 300);
    }, 3500);
}
