// Configuration
const API_BASE_URL = 'http://localhost:8000';

// Global variables
let currentUser = null;
let allCourses = [];
let allUsers = [];

// DOM Elements
const loginContainer = document.getElementById('loginContainer');
const dashboardContainer = document.getElementById('dashboardContainer');
const loginForm = document.getElementById('loginForm');
const messageDiv = document.getElementById('message');

// Initialize app
window.onload = function() {
    checkAuthStatus();
    setupEventListeners();
};

// Check authentication status
function checkAuthStatus() {
    const token = localStorage.getItem('access_token');
    if (token) {
        try {
            const payload = JSON.parse(atob(token.split('.')[1]));
            if (payload.exp > Date.now() / 1000) {
                showDashboard();
                return;
            }
        } catch (e) {
            console.error('Invalid token');
        }
        localStorage.removeItem('access_token');
    }
}

// Setup event listeners
function setupEventListeners() {
    // Login form
    loginForm.addEventListener('submit', handleLogin);
    
    // Navigation
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', handleNavigation);
    });
    
    // Course form
    document.getElementById('courseForm').addEventListener('submit', handleCourseCreation);
    
    // Video upload form
    document.getElementById('videoUploadForm').addEventListener('submit', handleVideoUpload);
    
    // Stream form
    document.getElementById('streamForm').addEventListener('submit', handleStreamCreation);
    
    // Enroll form
    document.getElementById('enrollForm').addEventListener('submit', handleEnrollment);
    
    // Search functionality
    document.getElementById('courseSearch').addEventListener('input', filterCourses);
    
    // Modal close on outside click
    window.addEventListener('click', handleModalClose);
}

// Authentication Functions
async function handleLogin(e) {
    e.preventDefault();
    
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    const loginBtn = document.getElementById('loginBtn');
    
    setLoading(loginBtn, true, 'Logging in...');
    
    try {
        const response = await fetch(`${API_BASE_URL}/admin/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ email, password })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            localStorage.setItem('access_token', data.access_token);
            showMessage('Login successful!', 'success');
            setTimeout(showDashboard, 1000);
        } else {
            throw new Error(data.detail || 'Login failed');
        }
        
    } catch (error) {
        console.error('Login error:', error);
        showMessage(`Login failed: ${error.message}`, 'error');
    } finally {
        setLoading(loginBtn, false, '<i class="fas fa-sign-in-alt"></i> Login');
    }
}

function logout() {
    localStorage.removeItem('access_token');
    currentUser = null;
    loginContainer.style.display = 'flex';
    dashboardContainer.style.display = 'none';
    showMessage('Logged out successfully', 'success');
}

// Dashboard Functions
function showDashboard() {
    loginContainer.style.display = 'none';
    dashboardContainer.style.display = 'block';
    
    // Load dashboard data
    loadDashboardStats();
    loadDashboardData();
    
    // Set user info
    const token = localStorage.getItem('access_token');
    if (token) {
        try {
            const payload = JSON.parse(atob(token.split('.')[1]));
            document.getElementById('userEmail').textContent = payload.email || 'admin@gmail.com';
        } catch (e) {
            console.error('Error parsing token');
        }
    }
}

// Navigation Functions
function handleNavigation(e) {
    e.preventDefault();
    
    const section = e.target.closest('.nav-item').dataset.section;
    
    // Update active nav item
    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.remove('active');
    });
    e.target.closest('.nav-item').classList.add('active');
    
    // Show corresponding section
    document.querySelectorAll('.content-section').forEach(section => {
        section.classList.remove('active');
    });
    document.getElementById(`${section}Section`).classList.add('active');
    
    // Update page title
    const titles = {
        dashboard: 'Dashboard',
        courses: 'Course Management',
        videos: 'Video Management',
        livestream: 'Live Stream Management',
        users: 'User Management',
        enrollment: 'Enrollment Management',
        slider: 'Slider Management'
    };
    document.getElementById('pageTitle').textContent = titles[section];
    
    // Load section-specific data
    loadSectionData(section);
}

function loadSectionData(section) {
    switch(section) {
        case 'courses':
            loadCourses();
            break;
        case 'users':
            loadUsers();
            break;
        case 'livestream':
            loadActiveStreams();
            break;
        case 'slider':
            loadSliderData();
            break;
    }
}

// Dashboard Data Functions
async function loadDashboardStats() {
    try {
        // Load dashboard data which includes all stats
        const dashboardResponse = await apiCall('/admin/dashboard');
        console.log('Dashboard response:', dashboardResponse);
        
        if (dashboardResponse) {
            // Set total courses from activeCourses field
            document.getElementById('totalCourses').textContent = dashboardResponse.activeCourses || 0;
            
            // Set total users
            document.getElementById('totalUsers').textContent = dashboardResponse.total_users || 0;
            
            // Set total sliders
            document.getElementById('activeStreams').textContent = dashboardResponse.total_sliders || 0;
            
            // Calculate total videos from top courses
            let totalVideos = 0;
            if (dashboardResponse.top_courses) {
                dashboardResponse.top_courses.forEach(course => {
                    if (course.videos) {
                        totalVideos += course.videos.length;
                    }
                });
            }
            document.getElementById('totalVideos').textContent = totalVideos;
        }
        
    } catch (error) {
        console.error('Error loading dashboard stats:', error);
        // Set default values on error
        document.getElementById('totalCourses').textContent = '0';
        document.getElementById('totalUsers').textContent = '0';
        document.getElementById('totalVideos').textContent = '0';
        document.getElementById('activeStreams').textContent = '0';
    }
}

async function loadDashboardData() {
    try {
        const response = await apiCall('/admin/dashboard');
        const dashboardDiv = document.getElementById('dashboardData');
        
        if (response) {
            // Display recent activity from dashboard data
            let activityHtml = '<div class="activity-list">';
            
            if (response.users && response.users.length > 0) {
                activityHtml += '<h4>Recent Users:</h4><ul>';
                response.users.slice(0, 5).forEach(user => {
                    activityHtml += `<li>${user.name || 'Unknown'} (${user.email || 'No email'})</li>`;
                });
                activityHtml += '</ul>';
            }
            
            if (response.top_courses && response.top_courses.length > 0) {
                activityHtml += '<h4>Top Courses:</h4><ul>';
                response.top_courses.slice(0, 5).forEach(course => {
                    activityHtml += `<li>${course.title} - ₹${course.price}</li>`;
                });
                activityHtml += '</ul>';
            }
            
            activityHtml += '</div>';
            dashboardDiv.innerHTML = activityHtml;
        } else {
            dashboardDiv.innerHTML = '<p>No dashboard data available</p>';
        }
    } catch (error) {
        console.error('Dashboard data error:', error);
        document.getElementById('dashboardData').innerHTML = '<p>Error loading dashboard data</p>';
    }
}

// Course Management Functions
async function loadCourses() {
    try {
        const response = await apiCall('/admin/courses');
        
        console.log('Courses response:', response);
        if (response && response.courses) {
            allCourses = response.courses;
            displayCourses(allCourses);
            populateCourseSelect();
        } else {
            document.getElementById('coursesGrid').innerHTML = '<p>No courses found</p>';
        }
    } catch (error) {
        console.error('Courses loading error:', error);
        document.getElementById('coursesGrid').innerHTML = '<p>Error loading courses</p>';
    }
}

function displayCourses(courses) {
    const grid = document.getElementById('coursesGrid');
    
    if (!courses || courses.length === 0) {
        grid.innerHTML = '<p>No courses found</p>';
        return;
    }
    
    grid.innerHTML = courses.map(course => `
        <div class="course-card">
            <img src="${course.image_url}" alt="${course.title}" class="course-image" 
                 onerror="this.src='https://via.placeholder.com/320x200?text=No+Image'">
            <div class="course-info">
                <h4>${course.title}</h4>
                <p class="instructor">By: ${course.instructor}</p>
                <p class="price">₹${course.price}</p>
                <p class="rating">⭐ ${course.rating}/5</p>
                <div class="course-actions">
                    <button class="btn btn-primary btn-sm" onclick="viewCourseDetails('${course.id}')">
                        <i class="fas fa-eye"></i> View
                    </button>
                    <button class="btn btn-secondary btn-sm" onclick="editCourse('${course.id}')">
                        <i class="fas fa-edit"></i> Edit
                    </button>
                    <button class="btn btn-danger btn-sm" onclick="deleteCourse('${course.id}')">
                        <i class="fas fa-trash"></i> Delete
                    </button>
                </div>
            </div>
        </div>
    `).join('');
}

function filterCourses() {
    const searchTerm = document.getElementById('courseSearch').value.toLowerCase();
    const filteredCourses = allCourses.filter(course => 
        course.title.toLowerCase().includes(searchTerm) ||
        course.instructor.toLowerCase().includes(searchTerm) ||
        course.category?.toLowerCase().includes(searchTerm)
    );
    displayCourses(filteredCourses);
}

async function handleCourseCreation(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const createBtn = document.getElementById('createCourseBtn');
    
    setLoading(createBtn, true, 'Creating...');
    
    try {
        const response = await fetch(`${API_BASE_URL}/admin/courses/add`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
                'token': localStorage.getItem('access_token')
            },
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showMessage('Course created successfully!', 'success');
            closeModal('createCourseModal');
            e.target.reset();
            loadCourses();
        } else {
            throw new Error(data.detail || 'Failed to create course');
        }
        
    } catch (error) {
        showMessage(`Error: ${error.message}`, 'error');
    } finally {
        setLoading(createBtn, false, 'Create Course');
    }
}

async function viewCourseDetails(courseId) {
    try {
        const response = await apiCall(`/admin/courses/details/${courseId}`);
        
        if (response.success && response.data) {
            const course = response.data;
            const content = document.getElementById('courseDetailsContent');
            
            let videosHtml = '';
            if (course.videos && course.videos.length > 0) {
                videosHtml = `
                    <h4>Videos (${course.videos.length}):</h4>
                    <ul>
                        ${course.videos.map(video => `
                            <li><strong>${video.title}</strong> - ${video.description}</li>
                        `).join('')}
                    </ul>
                `;
            }
            
            content.innerHTML = `
                <div class="course-details">
                    <img src="${course.image_url}" alt="${course.title}" 
                         onerror="this.src='https://via.placeholder.com/400x250?text=No+Image'">
                    <h2>${course.title}</h2>
                    <p><strong>Instructor:</strong> ${course.instructor}</p>
                    <p><strong>Description:</strong> ${course.description}</p>
                    <p><strong>Price:</strong> ₹${course.price}</p>
                    <p><strong>Rating:</strong> ${course.rating}/5</p>
                    <p><strong>Category:</strong> ${course.category || 'N/A'}</p>
                    <p><strong>Language:</strong> ${course.content_language || 'N/A'}</p>
                    <p><strong>Visible:</strong> ${course.visible ? 'Yes' : 'No'}</p>
                    ${videosHtml}
                </div>
            `;
            
            showModal('courseDetailsModal');
        }
    } catch (error) {
        showMessage('Error loading course details', 'error');
    }
}

async function deleteCourse(courseId) {
    if (!confirm('Are you sure you want to delete this course?')) return;
    
    try {
        const response = await apiCall(`/admin/courses/delete?course_id=${courseId}`, 'DELETE');
        
        if (response.success) {
            showMessage('Course deleted successfully!', 'success');
            loadCourses();
        } else {
            throw new Error('Failed to delete course');
        }
    } catch (error) {
        showMessage('Error deleting course', 'error');
    }
}

// Video Management Functions
function populateCourseSelect() {
    const select = document.getElementById('courseSelect');
    select.innerHTML = '<option value="">Select Course</option>';
    
    allCourses.forEach(course => {
        select.innerHTML += `<option value="${course.id}">${course.title}</option>`;
    });
}

async function loadVideos() {
    const courseId = document.getElementById('courseSelect').value;
    if (!courseId) {
        showMessage('Please select a course first', 'error');
        return;
    }
    
    try {
        const response = await apiCall(`/admin/video/${courseId}`);
        const grid = document.getElementById('videosGrid');
        
        if (response.success && response.data && response.data.length > 0) {
            grid.innerHTML = response.data.map(video => `
                <div class="video-card">
                    <div class="video-thumbnail">
                        <i class="fas fa-play"></i>
                    </div>
                    <div class="video-info">
                        <h4>${video.title}</h4>
                        <p>${video.description}</p>
                        <p><strong>Order:</strong> ${video.order}</p>
                        <button class="btn btn-primary btn-sm" onclick="playVideo('${video.video_url}')">
                            <i class="fas fa-play"></i> Play
                        </button>
                    </div>
                </div>
            `).join('');
        } else {
            grid.innerHTML = '<p>No videos found for this course</p>';
        }
    } catch (error) {
        document.getElementById('videosGrid').innerHTML = '<p>Error loading videos</p>';
    }
}

async function handleVideoUpload(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const uploadBtn = document.getElementById('uploadVideoBtn');
    
    setLoading(uploadBtn, true, 'Uploading...');
    
    try {
        const response = await fetch(`${API_BASE_URL}/admin/video/upload`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
                'token': localStorage.getItem('access_token')
            },
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showMessage('Video uploaded successfully!', 'success');
            closeModal('uploadVideoModal');
            e.target.reset();
        } else {
            throw new Error(data.detail || 'Failed to upload video');
        }
        
    } catch (error) {
        showMessage(`Error: ${error.message}`, 'error');
    } finally {
        setLoading(uploadBtn, false, 'Upload Video');
    }
}

// Live Stream Functions
async function loadActiveStreams() {
    try {
        const response = await apiCall('/admin/live/active');
        const grid = document.getElementById('streamsGrid');
        
        if (response.success && response.data && response.data.length > 0) {
            grid.innerHTML = response.data.map(stream => `
                <div class="stream-card">
                    <div class="stream-status active">● LIVE</div>
                    <h4>${stream.title}</h4>
                    <p>${stream.description}</p>
                    <p><strong>Stream ID:</strong> ${stream.stream_id}</p>
                    <div class="stream-actions">
                        <button class="btn btn-primary btn-sm" onclick="watchStream('${stream.stream_id}')">
                            <i class="fas fa-eye"></i> Watch
                        </button>
                        <button class="btn btn-danger btn-sm" onclick="stopStream('${stream.stream_id}')">
                            <i class="fas fa-stop"></i> Stop
                        </button>
                    </div>
                </div>
            `).join('');
        } else {
            grid.innerHTML = '<p>No active streams found</p>';
        }
    } catch (error) {
        document.getElementById('streamsGrid').innerHTML = '<p>Error loading streams</p>';
    }
}

async function handleStreamCreation(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const data = Object.fromEntries(formData);
    const createBtn = document.getElementById('createStreamBtn');
    
    setLoading(createBtn, true, 'Creating...');
    
    try {
        const response = await apiCall('/admin/live/create', 'POST', data);
        
        if (response.success) {
            showMessage('Stream created successfully!', 'success');
            closeModal('createStreamModal');
            e.target.reset();
            loadActiveStreams();
        } else {
            throw new Error('Failed to create stream');
        }
        
    } catch (error) {
        showMessage(`Error: ${error.message}`, 'error');
    } finally {
        setLoading(createBtn, false, 'Create Stream');
    }
}

// User Management Functions
async function loadUsers() {
    try {
        const response = await apiCall('/admin/users');
        const container = document.getElementById('usersTable');
        console.log('Users response:', response);
        
        if (response && response.users && response.users.length > 0) {
            allUsers = response.users;
            container.innerHTML = `
                <table class="table">
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Name</th>
                            <th>Email</th>
                            <th>Created At</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${response.users.map(user => `
                            <tr>
                                <td>${user.id}</td>
                                <td>${user.name || 'N/A'}</td>
                                <td>${user.email || 'N/A'}</td>
                                <td>${user.created_at || 'N/A'}</td>
                                <td>
                                    <button class="btn btn-primary btn-sm" onclick="viewUser('${user.id}')">
                                        <i class="fas fa-eye"></i> View
                                    </button>
                                </td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            `;
        } else {
            container.innerHTML = '<p>No users found</p>';
        }
    } catch (error) {
        console.error('Users loading error:', error);
        document.getElementById('usersTable').innerHTML = '<p>Error loading users</p>';
    }
}

// Enrollment Functions
async function loadEnrollments() {
    const userId = document.getElementById('userIdInput').value;
    if (!userId) {
        showMessage('Please enter a user ID', 'error');
        return;
    }
    
    try {
        const response = await apiCall(`/admin/enrolled/${userId}`);
        const grid = document.getElementById('enrollmentsGrid');
        
        if (response.success && response.data && response.data.length > 0) {
            grid.innerHTML = response.data.map(enrollment => `
                <div class="course-card">
                    <div class="course-info">
                        <h4>${enrollment.course_title || 'Course'}</h4>
                        <p><strong>Course ID:</strong> ${enrollment.course_id}</p>
                        <p><strong>Enrolled:</strong> ${enrollment.enrolled_date || 'N/A'}</p>
                        <p><strong>Status:</strong> ${enrollment.status || 'Active'}</p>
                    </div>
                </div>
            `).join('');
        } else {
            grid.innerHTML = '<p>No enrollments found for this user</p>';
        }
    } catch (error) {
        document.getElementById('enrollmentsGrid').innerHTML = '<p>Error loading enrollments</p>';
    }
}

async function handleEnrollment(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const data = Object.fromEntries(formData);
    const enrollBtn = document.getElementById('enrollBtn');
    
    setLoading(enrollBtn, true, 'Enrolling...');
    
    try {
        const response = await apiCall('/admin/enroll', 'POST', data);
        
        if (response.success) {
            showMessage('User enrolled successfully!', 'success');
            closeModal('enrollModal');
            e.target.reset();
        } else {
            throw new Error('Failed to enroll user');
        }
        
    } catch (error) {
        showMessage(`Error: ${error.message}`, 'error');
    } finally {
        setLoading(enrollBtn, false, 'Enroll User');
    }
}

// Slider Functions
async function loadSliderData() {
    try {
        const response = await apiCall('/admin/slider');
        const container = document.getElementById('sliderData');
        console.log('Slider response:', response);
        
        if (response && response.sliders) {
            if (response.sliders.length > 0) {
                container.innerHTML = `
                    <div class="slider-grid">
                        ${response.sliders.map(slider => `
                            <div class="slider-item">
                                <img src="${slider.img_url}" alt="${slider.title}" style="width: 100%; height: 200px; object-fit: cover; border-radius: 8px;">
                                <h4>${slider.title}</h4>
                                <p>${slider.description}</p>
                                <p><strong>ID:</strong> ${slider.id}</p>
                            </div>
                        `).join('')}
                    </div>
                    <p><strong>Total Sliders:</strong> ${response.total}</p>
                `;
            } else {
                container.innerHTML = '<p>No sliders found</p>';
            }
        } else {
            container.innerHTML = '<p>No slider data available</p>';
        }
    } catch (error) {
        console.error('Slider loading error:', error);
        document.getElementById('sliderData').innerHTML = '<p>Error loading slider data</p>';
    }
}

// Modal Functions
function showModal(modalId) {
    document.getElementById(modalId).style.display = 'block';
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

function showCreateCourseModal() {
    showModal('createCourseModal');
}

function showUploadVideoModal() {
    showModal('uploadVideoModal');
}

function showCreateStreamModal() {
    showModal('createStreamModal');
}

function showEnrollModal() {
    showModal('enrollModal');
}

function handleModalClose(e) {
    if (e.target.classList.contains('modal')) {
        e.target.style.display = 'none';
    }
}

// Utility Functions
async function apiCall(endpoint, method = 'GET', data = null) {
    const token = localStorage.getItem('access_token');
    
    const options = {
        method,
        headers: {
            'Authorization': `Bearer ${token}`,
            'token': token,
            'Content-Type': 'application/json',
        }
    };
    
    if (data && method !== 'GET') {
        options.body = JSON.stringify(data);
    }
    
    const response = await fetch(`${API_BASE_URL}${endpoint}`, options);
    
    if (response.status === 401) {
        logout();
        throw new Error('Session expired');
    }
    
    return await response.json();
}

function setLoading(button, loading, text) {
    if (loading) {
        button.disabled = true;
        button.innerHTML = `<div class="spinner"></div> ${text}`;
    } else {
        button.disabled = false;
        button.innerHTML = text;
    }
}

function showMessage(message, type) {
    messageDiv.innerHTML = `<div class="message ${type}">${message}</div>`;
    setTimeout(() => {
        messageDiv.innerHTML = '';
    }, 5000);
}

// Additional Functions (placeholders for future implementation)
function editCourse(courseId) {
    showMessage('Edit functionality coming soon', 'info');
}

function playVideo(videoUrl) {
    window.open(videoUrl, '_blank');
}

function watchStream(streamId) {
    showMessage('Stream viewer coming soon', 'info');
}

function stopStream(streamId) {
    showMessage('Stream stopped', 'success');
}

function viewUser(userId) {
    showMessage('User details coming soon', 'info');
}

// Test backend connection
fetch(`${API_BASE_URL}/`)
    .then(response => response.json())
    .then(data => console.log('Backend connected:', data))
    .catch(error => console.error('Backend connection failed:', error));