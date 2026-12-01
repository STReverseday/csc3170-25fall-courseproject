const SERVER_URL = "http://127.0.0.1:5000";
let currentLoginMode = 'user';


const LOCATIONS = ['TxC', 'TA', 'TB', 'TC', 'TD', 'Library', 'zhixin', 'Chengdao', 'Student Center', 'Daoyuan', 'Shaw', 'Gym'];


// 辅助函数

function setLoginMode(mode) {
    currentLoginMode = mode;
    const label = document.getElementById('account-label');
    const accountInput = document.getElementById('account');
    const visitorBtn = document.getElementById('visitor-mode');
    const adminBtn = document.getElementById('admin-mode');

    if (label && accountInput && visitorBtn && adminBtn) {
        if (mode === 'user') {
            label.textContent = 'Phone Number';
            accountInput.placeholder = 'Enter your phone number';
            visitorBtn.classList.add('active');
            adminBtn.classList.remove('active');
        } else {
            label.textContent = 'Account Name';
            accountInput.placeholder = 'Enter your admin account name';
            visitorBtn.classList.remove('active');
            adminBtn.classList.add('active');
        }
    }
    
    document.getElementById('message').textContent = '';
    document.getElementById('account').value = '';
    document.getElementById('password').value = '';
}

function handleDynamicLogin() {
    handleLogin(currentLoginMode); 
}

/** Checks if the user is authenticated and has the expected role. */
function checkAuth(expectedRole) {
    const role = sessionStorage.getItem('role');
    const id = sessionStorage.getItem(`${expectedRole}_id`);
    if (role !== expectedRole || !id) {
        alert("Session expired or not logged in. Please log in first.");
        window.location.href = '/web/';
        return false;
    }
    return true;
}

/** Logs out the user. */
function logout() {
    sessionStorage.clear();
    window.location.href = '/web/';
}

/** Toggles tab visibility. */
function showTab(tabId) {
    document.querySelectorAll('.tab-content').forEach(div => div.classList.remove('active'));
    
    const targetTab = document.getElementById(tabId);
    if (targetTab) {
        targetTab.classList.add('active');
    }

    document.querySelectorAll('.tab-buttons button').forEach(button => {
        button.classList.remove('active');
        
        if (button.getAttribute('onclick').includes(`'${tabId}'`)) {
            button.classList.add('active');
        }
    });
}

/** Dynamically populates location dropdown menus. */
function populateLocationDropdown(selectId) {
    const select = document.getElementById(selectId);
    if (!select) return;
    
    select.innerHTML = ''; 
    LOCATIONS.forEach(location => {
        const option = document.createElement('option');
        option.value = location;
        option.textContent = location;
        select.appendChild(option);
    });
}

function populateAllLocationDropdown(id) {
    const select = document.getElementById(id);
    if (!select) return; 

    const initialOption = select.querySelector('option');
    select.innerHTML = ''; 

    const defaultOption = document.createElement('option');
    defaultOption.value = "";
    defaultOption.textContent = "All Locations"; 
    select.appendChild(defaultOption);

    LOCATIONS.forEach(location => {
        const option = document.createElement('option');
        option.value = location;
        option.textContent = location;
        select.appendChild(option);
    });
}

const NOTIF_STORAGE_KEY = 'last_notif_check';


/** Helper function: Checks if reservation is in the future. */
function isFutureReservation(dateStr, timeStr) {

    const now = new Date();
    

    const currentDateStr = now.getFullYear() + '-' + 
                           String(now.getMonth() + 1).padStart(2, '0') + '-' + 
                           String(now.getDate()).padStart(2, '0');
    const currentTimeStr = String(now.getHours()).padStart(2, '0') + ':' + 
                           String(now.getMinutes()).padStart(2, '0') + ':' +
                           String(now.getSeconds()).padStart(2, '0');

    if (dateStr > currentDateStr) return true;
    if (dateStr < currentDateStr) return false;

    const scheduledTimePart = timeStr.substring(0, 5); // 取 HH:MM
    const currentTimePart = currentTimeStr.substring(0, 5); // 取 HH:MM

    if (scheduledTimePart > currentTimePart) return true;
    return false;
}

/** Formats report data into a displayable structure. */
function renderReportTable(data) {
    let html = `
        <p><strong>Report Date:</strong> ${data.report_date}</p>
        <p><strong>Total Reservations (All Statuses):</strong> ${data.total_reservations_all_status}</p>
        <p><strong>Total Unique Visitors:</strong> ${data.total_unique_visitors}</p>
        <p><strong>Total Approved Reservations:</strong> ${data.total_approved_reservations}</p>
        <p><strong>Pending Requests Today:</strong> ${data.pending_requests_today}</p>
        
        <h3>Most Popular Locations</h3>
        <table>
            <thead>
                <tr><th>Location</th><th>Count</th></tr>
            </thead>
            <tbody>
    `;

    if (data.popular_locations && data.popular_locations.length > 0) {
        data.popular_locations.forEach(item => {
            // Note: Keys are case-sensitive as returned by backend
            html += `<tr><td>${item.Location}</td><td>${item.count}</td></tr>`; 
        });
    } else {
        html += `<tr><td colspan="2">No reservation records for this date.</td></tr>`;
    }
    
    html += `</tbody></table>`;
    return html;
}

// Login/Registration Logic

/** Handles Login (index.html) */
function handleLogin(role) {
    const account = document.getElementById('account').value.trim();
    const password = document.getElementById('password').value.trim();
    const messageElement = document.getElementById('message');

    if (!account || !password) {
        messageElement.className = 'message-error';
        messageElement.textContent = 'Account and password cannot be empty.';
        return;
    }

    messageElement.textContent = 'Logging in...';
    
    let endpoint = '';
    let loginData = {};

    if (role === 'user') {
        endpoint = "/api/user/login";
        loginData = { 'phone_number': account, 'password': password };
    } else if (role === 'admin') {
        endpoint = "/api/admin/login";
        loginData = { 'account_name': account, 'password': password };
    }

    fetch(SERVER_URL + endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(loginData)
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {

            sessionStorage.setItem('last_notif_check', new Date().toISOString());
            if (role === 'user') {
                sessionStorage.setItem('user_id', data.user_id);
                sessionStorage.setItem('user_name', data.name);
                sessionStorage.setItem('role', 'user');
                window.location.href = '/web/user_dashboard'; 
            } else {
                sessionStorage.setItem('admin_id', data.admin_id);
                sessionStorage.setItem('admin_name', data.name);
                sessionStorage.setItem('role', 'admin');
                window.location.href = '/web/admin_dashboard'; 
            }
        } else {
            messageElement.className = 'message-error';
            messageElement.textContent = data.message || 'Login failed. Please check your account or password.';
        }
    })
    .catch(error => {
        messageElement.className = 'message-error';
        messageElement.textContent = `Network or server error: ${error.message}`;
        console.error('Login Error:', error);
    });
}

/** Handles Registration (register.html) */
function handleRegistration() {
    const name = document.getElementById('name').value.trim();
    const phone = document.getElementById('phone').value.trim();
    const password = document.getElementById('password').value.trim();
    const affiliation = document.getElementById('affiliation').value.trim();
    const messageElement = document.getElementById('message');

    if (!name || !phone || !password || !affiliation) {
        messageElement.className = 'message-error';
        messageElement.textContent = 'All fields are required.';
        return;
    }

    messageElement.textContent = 'Submitting registration...';

    const registrationData = { name, phone_number: phone, password, affiliation };
    
    fetch(SERVER_URL + "/api/user/register", {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(registrationData)
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            messageElement.className = 'message-success';
            messageElement.textContent = `Registration successful! Your User ID: ${data.user_id}. Please return to login.`;
            document.getElementById('name').value = '';
            document.getElementById('phone').value = '';
            document.getElementById('password').value = '';
            document.getElementById('affiliation').value = '';
        } else {
            messageElement.className = 'message-error';
            messageElement.textContent = `Registration failed: ${data.message || 'Unknown error'}`;
        }
    })
    .catch(error => {
        messageElement.className = 'message-error';
        messageElement.textContent = `Network Error: ${error.message}`;
        console.error('Registration Error:', error);
    });
}

/** Handles New Reservation Submission (user_dashboard.html) */
function submitNewReservation() {
    if (!checkAuth('user')) return;
    
    const user_id = sessionStorage.getItem('user_id');
    const scheduled_date = document.getElementById('submit_date').value.trim();
    const scheduled_time = document.getElementById('submit_time').value.trim() + ':00'; // Append seconds
    const location = document.getElementById('submit_location').value.trim();
    const purpose = document.getElementById('submit_purpose').value.trim();
    const messageElement = document.getElementById('submit-message');

    if (!scheduled_date || !scheduled_time || !location || !purpose) {
        messageElement.className = 'message-error';
        messageElement.textContent = 'All fields are required for submission.';
        return;
    }

    if (!isFutureReservation(scheduled_date, scheduled_time)) {
        messageElement.className = 'message-error';
        messageElement.textContent = 'Reservation time must be in the future. Please select a later date or time.';
        return;
    }
    
    const submitData = { user_id, scheduled_date, scheduled_time, location, purpose };
    messageElement.textContent = 'Submitting reservation...';

    fetch(SERVER_URL + "/api/reservation/submit", {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(submitData)
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            messageElement.className = 'message-success';
            messageElement.textContent = `Reservation submitted successfully (ID: ${data.reservation_id}). Awaiting admin approval.`;
            // Switch to view tab and reload list
            showTab('view');
            loadReservations();
        } else {
            messageElement.className = 'message-error';
            messageElement.textContent = `Submission failed: ${data.message || 'Unknown error'}`;
        }
    })
    .catch(error => {
        messageElement.className = 'message-error';
        messageElement.textContent = `Network Error: ${error.message}`;
    });
}


// Visitor Core Functions (user_dashboard.html)
/** Loads visitor's reservation list */
function loadReservations() {
    if (!checkAuth('user')) return;
    const user_id = sessionStorage.getItem('user_id');
    const tbody = document.getElementById('reservations-table').querySelector('tbody');
    const messageElement = document.getElementById('view-message');
    
    tbody.innerHTML = '<tr><td colspan="7">Loading reservation records...</td></tr>';
    messageElement.textContent = '';

    fetch(SERVER_URL + `/api/user/reservations/${user_id}`, { method: 'GET' })
    .then(response => response.json())
    .then(data => {
        tbody.innerHTML = '';
        if (data.status === 'success' && data.reservations.length > 0) {
            data.reservations.forEach(res => {
                const isFuture = isFutureReservation(res.Scheduled_Date, res.Scheduled_Time);
                console.log(`Res ID: ${res.Reservation_ID}, Status: ${res.Status}, Scheduled: ${res.Scheduled_Date} ${res.Scheduled_Time}, Is Future: ${isFuture}`);
                const row = tbody.insertRow();
                
                row.insertCell().textContent = res.Reservation_ID;
                row.insertCell().textContent = res.Scheduled_Date;
                row.insertCell().textContent = res.Scheduled_Time;
                row.insertCell().textContent = res.Location;
                row.insertCell().textContent = res.Purpose;
                row.insertCell().textContent = res.Status;

                const actionsCell = row.insertCell();
                actionsCell.className = 'reservation-actions';
                
                // Allow modification/deletion only if in the future AND Pending/Approved (as per standard practice)
                if (isFuture && (res.Status === 'Pending' || res.Status === 'Approved')) {
                    const modifyBtn = document.createElement('button');
                    modifyBtn.textContent = 'Modify';
                    modifyBtn.onclick = () => openModifyModal(res);
                    actionsCell.appendChild(modifyBtn);

                    const deleteBtn = document.createElement('button');
                    deleteBtn.textContent = 'Delete';
                    deleteBtn.onclick = () => deleteReservation(res.Reservation_ID);
                    actionsCell.appendChild(deleteBtn);
                } else {
                    actionsCell.textContent = 'No actions or Expired';
                }
            });
        } else {
            tbody.innerHTML = '<tr><td colspan="7">You have no reservation records.</td></tr>';
        }
    })
    .catch(error => {
        messageElement.className = 'message-error';
        messageElement.textContent = `Load failed: ${error.message}`;
        tbody.innerHTML = '<tr><td colspan="7">Load failed</td></tr>';
    });
}


/** Opens the modification modal/form */
function openModifyModal(res) {
    document.getElementById('modifying-res-id').textContent = res.Reservation_ID;
    document.getElementById('mod_date').value = res.Scheduled_Date;
    document.getElementById('mod_time').value = res.Scheduled_Time.substring(0, 5); 
    document.getElementById('mod_location').value = res.Location;
    document.getElementById('mod_purpose').value = res.Purpose;
    document.getElementById('modify-modal').style.display = 'block';
    document.getElementById('modify-message').textContent = '';
    showTab('view');
}

/** Confirms reservation modification */
function confirmModifyReservation() {
    const reservation_id = document.getElementById('modifying-res-id').textContent.trim();
    const user_id = sessionStorage.getItem('user_id'); // Included for safety, though backend might ignore
    const scheduled_date = document.getElementById('mod_date').value.trim();
    const scheduled_time = document.getElementById('mod_time').value.trim() + ':00';
    const location = document.getElementById('mod_location').value.trim();
    const purpose = document.getElementById('mod_purpose').value.trim();
    const messageElement = document.getElementById('modify-message');

    if (!scheduled_date || !scheduled_time || !location || !purpose) {
        messageElement.className = 'message-error';
        messageElement.textContent = 'All fields are required.';
        return;
    }

    if (!isFutureReservation(scheduled_date, scheduled_time)) {
        messageElement.className = 'message-error';
        messageElement.textContent = 'Reservation time must be in the future. Please select a later date or time.';
        return;
    }
    
    // The backend modify_reservation ignores user_id but we pass it anyway
    const modifyData = { reservation_id, user_id, scheduled_date, scheduled_time, location, purpose };
    
    messageElement.textContent = 'Submitting modification...';

    fetch(SERVER_URL + "/api/reservation/modify", {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(modifyData)
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            messageElement.className = 'message-success';
            messageElement.textContent = `Modification successful! New Status: ${data.new_status || 'Updated'}. Refreshing list in 3 seconds...`;
            
            // --- 关键修改：3秒后刷新列表并关闭弹窗 ---
            setTimeout(() => {
                document.getElementById('modify-modal').style.display = 'none'; // 关闭弹窗
                loadReservations(); // 刷新预约列表
            }, 3000); // 3000 毫秒 = 3 秒

        } else {
            messageElement.className = 'message-error';
            messageElement.textContent = `Modification failed: ${data.message || 'Unknown error'}`;
        }
    })
    .catch(error => {
        messageElement.className = 'message-error';
        messageElement.textContent = `Network Error: ${error.message}`;
    });
}

/** Deletes a reservation */
function deleteReservation(reservation_id) {
    if (!checkAuth('user') || !confirm(`Are you sure you want to delete reservation ID ${reservation_id}?`)) {
        return;
    }
    
    const user_id = sessionStorage.getItem('user_id');
    // Backend delete_reservation requires both IDs for security
    const deleteData = { reservation_id, user_id }; 
    
    fetch(SERVER_URL + "/api/reservation/delete", {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(deleteData)
    })
    .then(response => response.json())
    .then(data => {
        const viewMessage = document.getElementById('view-message');
        if (data.status === 'success') {
            viewMessage.className = 'message-success';
            viewMessage.textContent = `Reservation ID ${reservation_id} deleted successfully.`;
            loadReservations();
        } else {
            viewMessage.className = 'message-error';
            viewMessage.textContent = `Deletion failed: ${data.message || 'Unknown error'}`;
        }
    })
    .catch(error => {
        document.getElementById('view-message').textContent = `Network Error: ${error.message}`;
    });
}


// Administrator Core Functions (admin_dashboard.html)

function loadAdminInfo() {
    if (!checkAuth('admin')) return;

    const admin_id = sessionStorage.getItem('admin_id');
    const messageElement = document.getElementById('modify-admin-message');
   
    document.getElementById('admin-id-display').textContent = admin_id;
    document.getElementById('mod_admin_password').value = ''; 
    messageElement.textContent = 'Loading administrator information...';
    messageElement.className = 'message';

    fetch(SERVER_URL + `/api/admin/info/${admin_id}`, { 
        method: 'GET' 
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success' && data.admin_info) {
            const info = data.admin_info;
            
            document.getElementById('mod_admin_account').value = info.Account_Name || ''; // Account Name
            document.getElementById('mod_admin_name').value = info.Name || '';             // Name
            document.getElementById('mod_admin_email').value = info.Email || '';           // Email
            
            messageElement.textContent = 'Current information loaded.';
            messageElement.className = 'message-success';
        } else {
            messageElement.className = 'message-error';
            messageElement.textContent = `Failed to load admin info: ${data.message || 'Data not found'}.`;
        }
    })
    .catch(error => {
        messageElement.className = 'message-error';
        messageElement.textContent = `Network Error: ${error.message}`;
        console.error('Failed to load admin info:', error);
    });
}/** Loads PENDING reservations list - UPDATED TO MATCH BACKEND ROUTE/METHOD */


function confirmModifyAdmin() {
    if (!checkAuth('admin')) return;

    const admin_id = sessionStorage.getItem('admin_id');
    
    const new_account_name = document.getElementById('mod_admin_account').value.trim();
    const new_name = document.getElementById('mod_admin_name').value.trim();
    const new_email = document.getElementById('mod_admin_email').value.trim();
    const new_password = document.getElementById('mod_admin_password').value.trim(); 

    const messageElement = document.getElementById('modify-admin-message');

    if (!new_account_name || !new_name || !new_email) {
        messageElement.className = 'message-error';
        messageElement.textContent = 'Account Name, Name, and Email are required.';
        return;
    }

    const modifyData = { 
        admin_id: admin_id,
        account_name: new_account_name, 
        name: new_name,
        email: new_email,
        password: new_password 
    };
    
    messageElement.textContent = 'Saving changes...';

    fetch(SERVER_URL + "/api/admin/modify", {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(modifyData)
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            messageElement.className = 'message-success';
            messageElement.textContent = 'Information updated successfully! Reloading page...';
            
            sessionStorage.setItem('admin_name', new_name); 
            setTimeout(() => {
                 window.location.reload(); 
            }, 1000); 

        } else {
            messageElement.className = 'message-error';
            messageElement.textContent = `Update failed: ${data.message || 'Unknown error'}`;
        }
    })
    .catch(error => {
        messageElement.className = 'message-error';
        messageElement.textContent = `Network Error: ${error.message}`;
    });
}

function loadPendingReservations() {
    if (!checkAuth('admin')) return;
    const tbody = document.getElementById('pending-reservations-table').querySelector('tbody');
    const messageElement = document.getElementById('pending-message');

    tbody.innerHTML = '<tr><td colspan="8">Loading pending reservations...</td></tr>';
    messageElement.textContent = '';

    fetch(SERVER_URL + `/api/admin/reservations`, { 
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status: 'Pending' }) 
    })
    .then(response => response.json())
    .then(data => {
        tbody.innerHTML = '';
        if (data.status === 'success' && data.reservations.length > 0) {
            data.reservations.forEach(res => {
                const row = tbody.insertRow();
                row.insertCell().textContent = res.Reservation_ID;
                row.insertCell().textContent = res.User_ID;
                row.insertCell().textContent = res.User_Name; 
                row.insertCell().textContent = res.Scheduled_Date;
                row.insertCell().textContent = res.Scheduled_Time;
                row.insertCell().textContent = res.Location;
                row.insertCell().textContent = res.Purpose;

                const actionsCell = row.insertCell();
                actionsCell.className = 'reservation-actions';
                
                const approveBtn = document.createElement('button');
                approveBtn.textContent = 'Approve';
                approveBtn.onclick = () => handleReservationAction(res.Reservation_ID, 'Approved');
                actionsCell.appendChild(approveBtn);

                const rejectBtn = document.createElement('button');
                rejectBtn.textContent = 'Reject';
                rejectBtn.onclick = () => handleReservationAction(res.Reservation_ID, 'Denied'); // Backend uses 'Denied'
                actionsCell.appendChild(rejectBtn);
            });
        } else {
            tbody.innerHTML = '<tr><td colspan="8">No pending reservations at this time.</td></tr>';
        }
    })
    .catch(error => {
        messageElement.className = 'message-error';
        messageElement.textContent = `Load failed: ${error.message}`;
        tbody.innerHTML = '<tr><td colspan="8">Load failed</td></tr>';
    });
}

function handleReservationAction(reservation_id, decision) { // decision is 'Approved' or 'Denied'
    if (!checkAuth('admin')) return;
    
    const admin_id = sessionStorage.getItem('admin_id');
    const actionData = { reservation_id, admin_id, decision }; 
    
    fetch(SERVER_URL + "/api/admin/decision", { 
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(actionData)
    })
    .then(response => response.json())
    .then(data => {
        const messageElement = document.getElementById('pending-message');
        if (data.status === 'success') {
            messageElement.className = 'message-success';
            messageElement.textContent = `Reservation ID ${reservation_id} marked as ${decision} successfully.`;
            loadPendingReservations(); // Refresh list
        } else {
            messageElement.className = 'message-error';
            messageElement.textContent = `Processing failed: ${data.message || 'Unknown error'}`;
        }
    })
    .catch(error => {
        document.getElementById('pending-message').textContent = `Network Error: ${error.message}`;
    });
}

function loadAllReservations() {
    if (!checkAuth('admin')) return;
    const tbody = document.getElementById('all-reservations-table').querySelector('tbody');
    const messageElement = document.getElementById('all-reservations-message');

    const filterStartDate = document.getElementById('filter_start_date').value.trim();
    const filterEndDate = document.getElementById('filter_end_date').value.trim();
    const filterLocation = document.getElementById('filter_location').value.trim();

    let requestBody = {};
    if (filterStartDate) {
        requestBody.start_date = filterStartDate;
    }
    if (filterEndDate) {
        requestBody.end_date = filterEndDate;
    }
    if (filterLocation) {
        requestBody.location = filterLocation;
    }

    tbody.innerHTML = '<tr><td colspan="7">Loading all reservation records...</td></tr>';
    messageElement.textContent = '';

    fetch(SERVER_URL + `/api/admin/reservations`, { 
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(requestBody) 
    })
    .then(response => response.json())
    .then(data => {
        tbody.innerHTML = '';
        if (data.status === 'success' && data.reservations.length > 0) {
            data.reservations.forEach(res => {
                const row = tbody.insertRow();
                row.insertCell().textContent = res.Reservation_ID;
                row.insertCell().textContent = res.User_ID;
                row.insertCell().textContent = res.User_Name; // Available via JOIN in backend
                row.insertCell().textContent = `${res.Scheduled_Date} ${res.Scheduled_Time}`;
                row.insertCell().textContent = res.Location;
                row.insertCell().textContent = res.Purpose;
                row.insertCell().textContent = res.Status;
            });
        } else {
            tbody.innerHTML = '<tr><td colspan="7">No reservation records found.</td></tr>';
        }
    })
    .catch(error => {
        messageElement.className = 'message-error';
        messageElement.textContent = `Load failed: ${error.message}`;
        tbody.innerHTML = '<tr><td colspan="7">Load failed</td></tr>';
    });
}

/** Generates report - UPDATED TO MATCH BACKEND ROUTE/METHOD/BODY */
function generateReport() {
    if (!checkAuth('admin')) return;
    const reportDate = document.getElementById('report_date').value.trim();
    const reportOutput = document.getElementById('report-output');
    const messageElement = document.getElementById('report-message');

    if (!reportDate) {
        messageElement.className = 'message-error';
        messageElement.textContent = 'Please select a date.';
        return;
    }

    messageElement.textContent = 'Generating report...';
    reportOutput.innerHTML = '';

    fetch(SERVER_URL + `/api/admin/reports`, { 
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ date: reportDate }) 
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            messageElement.className = 'message-success';
            messageElement.textContent = `Report generated successfully.`;
            reportOutput.innerHTML = renderReportTable(data);
        } else {
            messageElement.className = 'message-error';
            messageElement.textContent = `Report generation failed: ${data.message || 'Unknown error'}`;
        }
    })
    .catch(error => {
        messageElement.className = 'message-error';
        messageElement.textContent = `Network Error: ${error.message}`;
    });
}