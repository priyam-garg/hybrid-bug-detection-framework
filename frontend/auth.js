// Authentication System
const AUTH_KEY = 'bug_detection_auth';
const USERS = {
    'admin': 'admin123',
    'user': 'user123',
    'teacher': 'teacher123'
};

// Check if user is logged in
function checkAuth() {
    const auth = localStorage.getItem(AUTH_KEY);
    if (auth) {
        const userData = JSON.parse(auth);
        if (userData.loggedIn && userData.username) {
            return userData;
        }
    }
    return null;
}

// Login function - now uses backend API
async function login(username, password) {
    try {
        const response = await fetch('http://localhost:5000/api/auth/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            credentials: 'include', // Include cookies for session
            body: JSON.stringify({ username, password })
        });
        
        if (!response.ok) {
            // If backend returns error, try fallback
            throw new Error(`Backend error: ${response.status}`);
        }
        
        const data = await response.json();
        
        if (data.success) {
            const authData = {
                loggedIn: true,
                username: data.user.username,
                userId: data.user.id,
                role: data.user.role,
                loginTime: new Date().toISOString()
            };
            localStorage.setItem(AUTH_KEY, JSON.stringify(authData));
            return true;
        }
        return false;
    } catch (error) {
        console.error('Login error:', error);
        // Fallback to local authentication if backend is not available
        if (USERS[username] && USERS[username] === password) {
            const authData = {
                loggedIn: true,
                username: username,
                loginTime: new Date().toISOString()
            };
            localStorage.setItem(AUTH_KEY, JSON.stringify(authData));
            return true;
        }
        // Re-throw error so caller can handle it
        throw error;
    }
}

// Logout function - now uses backend API
async function logout() {
    try {
        await fetch('http://localhost:5000/api/auth/logout', {
            method: 'POST',
            credentials: 'include'
        });
    } catch (error) {
        console.error('Logout error:', error);
    }
    localStorage.removeItem(AUTH_KEY);
    window.location.href = 'index.html';
}

// Handle login form submission
if (document.getElementById('loginForm')) {
    document.getElementById('loginForm').addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const username = document.getElementById('username').value.trim();
        const password = document.getElementById('password').value;
        const errorMessage = document.getElementById('errorMessage');
        
        // Clear previous errors
        errorMessage.textContent = '';
        errorMessage.classList.remove('show');
        
        if (!username || !password) {
            errorMessage.textContent = 'Please enter both username and password';
            errorMessage.classList.add('show');
            return;
        }
        
        const loginBtn = document.querySelector('#loginForm button[type="submit"]');
        const originalText = loginBtn.innerHTML;
        loginBtn.innerHTML = 'Logging in...';
        loginBtn.disabled = true;
        
        try {
            const success = await login(username, password);
            
            if (success) {
                window.location.href = 'dashboard.html';
            } else {
                errorMessage.textContent = 'Invalid username or password';
                errorMessage.classList.add('show');
                loginBtn.innerHTML = originalText;
                loginBtn.disabled = false;
            }
        } catch (error) {
            console.error('Login error:', error);
            errorMessage.textContent = 'Login failed. Please check if backend is running.';
            errorMessage.classList.add('show');
            loginBtn.innerHTML = originalText;
            loginBtn.disabled = false;
        }
    });
}

// Handle dashboard authentication
if (document.getElementById('usernameDisplay')) {
    const auth = checkAuth();
    if (!auth) {
        window.location.href = 'index.html';
    } else {
        document.getElementById('usernameDisplay').textContent = `Welcome, ${auth.username}`;
    }
}

// Handle logout button
if (document.getElementById('logoutBtn')) {
    document.getElementById('logoutBtn').addEventListener('click', function() {
        if (confirm('Are you sure you want to logout?')) {
            logout();
        }
    });
}

// Registration function
async function register(username, password, email = null) {
    try {
        const response = await fetch('http://localhost:5000/api/auth/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            credentials: 'include',
            body: JSON.stringify({ username, password, email })
        });
        
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Registration error:', error);
        return { success: false, error: 'Connection error. Please try again.' };
    }
}

// Handle create account button
if (document.getElementById('createAccountBtn')) {
    document.getElementById('createAccountBtn').addEventListener('click', function() {
        const modal = document.getElementById('registerModal');
        if (modal) {
            modal.style.display = 'flex';
        }
    });
}

// Handle modal close
if (document.getElementById('closeModal')) {
    document.getElementById('closeModal').addEventListener('click', function() {
        const modal = document.getElementById('registerModal');
        if (modal) {
            modal.style.display = 'none';
            // Reset form
            document.getElementById('registerForm').reset();
            document.getElementById('registerErrorMessage').textContent = '';
            document.getElementById('registerErrorMessage').classList.remove('show');
            document.getElementById('registerSuccessMessage').textContent = '';
            document.getElementById('registerSuccessMessage').classList.remove('show');
        }
    });
}

// Close modal when clicking outside
if (document.getElementById('registerModal')) {
    document.getElementById('registerModal').addEventListener('click', function(e) {
        if (e.target === this) {
            this.style.display = 'none';
            document.getElementById('registerForm').reset();
            document.getElementById('registerErrorMessage').textContent = '';
            document.getElementById('registerErrorMessage').classList.remove('show');
            document.getElementById('registerSuccessMessage').textContent = '';
            document.getElementById('registerSuccessMessage').classList.remove('show');
        }
    });
}

// Handle registration form submission
if (document.getElementById('registerForm')) {
    document.getElementById('registerForm').addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const username = document.getElementById('regUsername').value.trim();
        const email = document.getElementById('regEmail').value.trim();
        const password = document.getElementById('regPassword').value;
        const passwordConfirm = document.getElementById('regPasswordConfirm').value;
        const errorMessage = document.getElementById('registerErrorMessage');
        const successMessage = document.getElementById('registerSuccessMessage');
        
        // Clear previous messages
        errorMessage.textContent = '';
        errorMessage.classList.remove('show');
        successMessage.textContent = '';
        successMessage.classList.remove('show');
        
        // Validation
        if (!username || username.length < 3) {
            errorMessage.textContent = 'Username must be at least 3 characters long';
            errorMessage.classList.add('show');
            return;
        }
        
        if (!password || password.length < 6) {
            errorMessage.textContent = 'Password must be at least 6 characters long';
            errorMessage.classList.add('show');
            return;
        }
        
        if (password !== passwordConfirm) {
            errorMessage.textContent = 'Passwords do not match';
            errorMessage.classList.add('show');
            return;
        }
        
        const submitBtn = document.querySelector('#registerForm button[type="submit"]');
        const originalText = submitBtn.innerHTML;
        submitBtn.innerHTML = 'Creating Account...';
        submitBtn.disabled = true;
        
        const result = await register(username, password, email || null);
        
        if (result.success) {
            successMessage.textContent = 'Account created successfully! Redirecting to login...';
            successMessage.classList.add('show');
            
            // Auto-login after registration
            setTimeout(async () => {
                const loginSuccess = await login(username, password);
                if (loginSuccess) {
                    window.location.href = 'dashboard.html';
                } else {
                    // Close modal and show login form
                    document.getElementById('registerModal').style.display = 'none';
                    document.getElementById('username').value = username;
                    document.getElementById('password').value = '';
                    errorMessage.textContent = 'Account created! Please login.';
                    errorMessage.classList.add('show');
                }
            }, 1500);
        } else {
            errorMessage.textContent = result.error || 'Registration failed. Please try again.';
            errorMessage.classList.add('show');
            submitBtn.innerHTML = originalText;
            submitBtn.disabled = false;
        }
    });
}


