# Hybrid Static-Dynamic Analysis Framework for Bug Detection

A comprehensive web-based bug detection framework that combines static code analysis and dynamic runtime analysis to identify bugs, security vulnerabilities, and code quality issues.

## Features

### 🔐 Authentication System
- Secure login page with user authentication
- **Create Account** feature with registration modal
- Session management with backend API
- Database-backed user management
- Password hashing for security
- Default credentials: `admin` / `admin123`

### 🔍 Static Analysis
- Upload source code files for analysis
- Detects security vulnerabilities
- Identifies code quality issues
- Finds potential memory leaks
- Detects null pointer exceptions
- Type error detection

### ⚡ Dynamic Analysis
- Runtime code execution monitoring
- Memory usage tracking
- Execution time analysis
- Exception monitoring
- Resource leak detection
- Thread safety analysis

### 🚀 Hybrid Analysis
- Combines static and dynamic analysis
- Correlates findings from both methods
- Reduces false positives
- Provides verified bug reports
- Higher accuracy through cross-validation

### 📊 Results & Reports
- Comprehensive results dashboard
- Categorized findings (Critical, Warning, Info)
- Detailed issue descriptions
- Export functionality (JSON)
- Summary statistics

## Setup Instructions

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)
- Web browser (Chrome, Firefox, Edge, or Safari)

### Installation

1. **Install Python Dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   cd ..
   ```

2. **Start the Application**
   
   **Option 1: Start Both Servers Automatically (Recommended)**
   
   **Windows:**
   ```bash
   start_all.bat
   ```
   
   **Linux/Mac:**
   ```bash
   chmod +x start_all.sh
   ./start_all.sh
   ```
   
   **Option 2: Start Servers Separately**
   
   **Backend Server (Port 5000):**
   
   Windows:
   ```bash
   cd backend
   start_server.bat
   ```
   
   Linux/Mac:
   ```bash
   cd backend
   chmod +x start_server.sh
   ./start_server.sh
   ```
   
   **Frontend Server (Port 8000):**
   
   Windows:
   ```bash
   start_frontend.bat
   ```
   
   Linux/Mac:
   ```bash
   chmod +x start_frontend.sh
   ./start_frontend.sh
   ```

3. **Access the Application**
   - Open your browser and go to: `http://localhost:8000`
   - The frontend will communicate with the backend API automatically

## How to Use

1. **Login or Create Account**
   - Open `http://localhost:8000` in a web browser
   - **Option 1**: Use default credentials: `admin` / `admin123`
   - **Option 2**: Click "Create New Account" to register a new user
   - Or use: `user` / `user123` or `teacher` / `teacher123`

2. **Static Analysis**
   - Navigate to "Static Analysis" tab
   - Either paste code in the text editor OR upload source code files
   - Select analysis options (checkboxes)
   - Click "Run Static Analysis"
   - View real-time analysis results with detailed findings
   - Results include: SQL injection detection, null pointer checks, unused variables, memory leaks, etc.

3. **Dynamic Analysis**
   - Navigate to "Dynamic Analysis" tab
   - Either paste code in the text editor OR upload source code files
   - Select monitoring options
   - Click "Run Dynamic Analysis"
   - View runtime analysis results

4. **Hybrid Analysis**
   - Navigate to "Hybrid Analysis" tab
   - Upload source code files
   - Click "Run Hybrid Analysis"
   - View correlated results from both analyses

5. **View Results**
   - Navigate to "Results & Reports" tab
   - See summary statistics
   - Review all findings
   - Export results as JSON

## File Structure

```
├── frontend/              # Frontend files
│   ├── index.html        # Login page
│   ├── dashboard.html    # Main application dashboard
│   ├── styles.css        # Styling and UI design
│   ├── auth.js          # Authentication system
│   └── dashboard.js     # Dashboard functionality (frontend API calls)
│
├── backend/              # Backend files
│   ├── app.py           # Flask backend server with analysis engines
│   ├── database.py      # SQLite database models and operations
│   ├── bug_detection.db # SQLite database (created automatically)
│   ├── requirements.txt # Python dependencies
│   ├── start_server.bat # Windows backend startup script
│   └── start_server.sh  # Linux/Mac backend startup script
│
├── tests/                # Test files for analysis
│   ├── alltest.py       # Test file with 11 static analysis cases
│   ├── mixed_test.py    # Comprehensive test file with 14 different bug types
│   ├── test_code.py     # Sample test code
│   ├── test_code.js     # Sample JavaScript test code
│   ├── test_comprehensive.py  # 10 test cases for static analysis
│   ├── test_dynamic_analysis.py  # 20 test cases for dynamic analysis
│   ├── test_runtime_errors.py   # Various runtime error scenarios
│   ├── test_static_analysis.py  # Static analysis test cases
│   └── test_syntax_errors.py    # Syntax error test cases
│
├── start_frontend.bat    # Windows frontend startup script
├── start_frontend.sh     # Linux/Mac frontend startup script
├── start_all.bat         # Windows - start both servers
├── start_all.sh          # Linux/Mac - start both servers
├── .gitignore           # Git ignore file
└── README.md             # This file
```

## Technologies Used

### Frontend
- HTML5
- CSS3 (Modern styling with CSS Grid and Flexbox)
- Vanilla JavaScript (API integration)
- LocalStorage for session management

### Backend
- Python 3.x
- Flask (Web framework)
- Flask-CORS (Cross-origin resource sharing)
- SQLite (Database for users and analysis results)
- Werkzeug (Password hashing and security)
- AST (Abstract Syntax Tree) for code parsing
- Regular expressions for pattern matching

## Browser Compatibility

- Chrome (recommended)
- Firefox
- Edge
- Safari

## API Endpoints

The backend provides the following REST API endpoints:

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/register` - Create new user account
- `POST /api/auth/logout` - User logout
- `GET /api/auth/check` - Check authentication status

### Analysis
- `GET /api/health` - Health check endpoint
- `POST /api/analyze/static` - Static code analysis
  ```json
  {
    "code": "your code here",
    "filename": "example.py"
  }
  ```
- `POST /api/analyze/dynamic` - Dynamic runtime analysis
- `POST /api/analyze/hybrid` - Hybrid analysis (combines both)
- `POST /api/analyze/file` - File upload analysis

### Results & Statistics
- `GET /api/results` - Get saved analysis results (requires authentication)
- `GET /api/results/<id>` - Get specific analysis result
- `DELETE /api/results/<id>` - Delete analysis result
- `GET /api/statistics` - Get analysis statistics

## Analysis Capabilities

### Static Analysis Detects:
- ✅ SQL Injection vulnerabilities
- ✅ Null pointer exception risks (with smart detection - avoids false positives)
- ✅ Unused variables
- ✅ Memory leak potential (file handles, resource leaks)
- ✅ Deprecated API usage
- ✅ Code quality issues (long functions, mutable default arguments)
- ✅ Hardcoded secrets/passwords
- ✅ Security vulnerabilities
- ✅ Type errors (int + str, etc.)
- ✅ Invalid function/variable names
- ✅ Syntax errors (missing colons, unclosed strings, indentation issues)
- ✅ Performance anti-patterns (string concatenation in loops)
- ✅ Bare except clauses

### Dynamic Analysis Detects:
- ✅ Runtime exceptions (TypeError, AttributeError, ZeroDivisionError, IndexError, KeyError, NameError, RecursionError)
- ✅ Performance issues (nested loops, inefficient operations)
- ✅ Resource usage patterns (file handles, memory usage)
- ✅ Execution errors and runtime crashes
- ✅ Infinite loop risks
- ✅ Thread safety issues
- ✅ Exception handling problems

### Hybrid Analysis:
- ✅ Correlates static and dynamic findings
- ✅ Verifies issues found in both analyses
- ✅ Reduces false positives
- ✅ Provides verified bug reports

## Features Highlights

- **Modern UI**: Clean, professional interface with smooth animations, gradients, and hover effects
- **Responsive Design**: Works on desktop and mobile devices
- **Database Integration**: SQLite database for persistent storage of users and analysis results
- **User Management**: Create accounts, login, session management
- **Real Analysis**: Actual code parsing and analysis using Python AST
- **Comprehensive Reporting**: Detailed findings with location and severity
- **Export Capabilities**: Export results in JSON format
- **RESTful API**: Backend API can be used independently
- **Multi-language Support**: Analyzes Python, JavaScript, and other languages
- **File Upload**: Support for both Static and Dynamic analysis tabs
- **Smart Detection**: Avoids false positives with intelligent pattern matching

## Default Users

- Username: `admin`, Password: `admin123`
- Username: `user`, Password: `user123`
- Username: `teacher`, Password: `teacher123`

## Troubleshooting

### Backend not connecting?
- Make sure the Flask server is running on port 5000
- Check if port 5000 is not already in use
- Verify Python dependencies are installed: `pip install -r requirements.txt`

### CORS errors?
- The backend includes CORS support. If you see CORS errors, make sure Flask-CORS is installed.

### Analysis not working?
- Check browser console for errors
- Verify the backend is running: visit `http://localhost:5000/api/health`
- Make sure you've uploaded code or entered code in the editor

## Test Files

The project includes several test files for demonstration in the `tests/` directory:
- `tests/mixed_test.py` - Comprehensive test file with 14 different bug types
- `tests/alltest.py` - Test file with 11 static analysis cases
- `tests/test_comprehensive.py` - 10 test cases for static analysis
- `tests/test_dynamic_analysis.py` - 20 test cases for dynamic analysis
- `tests/test_runtime_errors.py` - Various runtime error scenarios
- `tests/test_syntax_errors.py` - Syntax error test cases

## Database

The application uses SQLite database (`backend/bug_detection.db`) for:
- **User Management**: Stores user accounts with hashed passwords
- **Analysis Results**: Saves all analysis results with metadata
- **Statistics**: Tracks analysis metrics and counts

The database is created automatically on first run. Default users are initialized automatically.

## Notes

- This framework performs real code analysis using Python's AST parser
- Static analysis works best with Python code, but can analyze other languages
- Dynamic analysis uses safe execution environment with controlled execution
- Analysis results are stored in both browser's localStorage and database (if logged in)
- The framework includes smart detection that avoids false positives (e.g., parameters with default values, safe method calls)
- File upload is supported for both Static and Dynamic analysis tabs
- User accounts can be created through the registration modal on the login page
- All passwords are securely hashed using Werkzeug

#   h y b r i d - b u g - d e t e c t i o n - f r a m e w o r k 
 
 