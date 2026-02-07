# 📦 INSTALLATION & SETUP GUIDE

## Prerequisites

Before starting, ensure you have:
- **Python 3.8+** installed ([Download](https://www.python.org/downloads/))
- **Node.js 16+** installed ([Download](https://nodejs.org/))
- **Git** installed ([Download](https://git-scm.com/))
- **MySQL client** (optional, for testing connections)

---

## 🔧 BACKEND SETUP (Python/Flask)

### Step 1: Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### Step 2: Install Dependencies

The `requirements.txt` file includes all necessary packages:

```bash
pip install -r requirements.txt
```

**What gets installed:**

| Package | Version | Purpose |
|---------|---------|---------|
| Flask | 2.3.3 | Web framework |
| Flask-CORS | 4.0.0 | Cross-Origin Resource Sharing |
| Flask-SQLAlchemy | 3.0.5 | ORM layer |
| Flask-JWT-Extended | 4.5.2 | JWT authentication |
| PyMySQL | 1.1.0 | MySQL driver |
| SQLAlchemy | 2.0.21 | Database toolkit |
| groq | 0.4.2 | Groq AI API client |
| werkzeug | 2.3.7 | WSGI utilities & security |
| cryptography | 41.0.3 | Encryption support |
| python-dotenv | 1.0.0 | Environment variables |
| gunicorn | 21.2.0 | Production WSGI server |
| python-dateutil | 2.8.2 | Date utilities |
| requests | 2.31.0 | HTTP client |

### Step 3: Configure Environment

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```env
# Flask Configuration
FLASK_ENV=development
DEBUG=True

# JWT Configuration (change this to a secure random string!)
JWT_SECRET=your-super-secret-key-change-this-in-production

# Database Configuration (Already provided)
MYSQL_ADDON_HOST=bq9kobzjk9mzttjmsccr-mysql.services.clever-cloud.com
MYSQL_ADDON_DB=bq9kobzjk9mzttjmsccr
MYSQL_ADDON_USER=ub6uo2mwatfwfpys
MYSQL_ADDON_PORT=3306
MYSQL_ADDON_PASSWORD=Vmr7eKEEPNf68FEDIs6W
DATABASE_URL=mysql+pymysql://ub6uo2mwatfwfpys:Vmr7eKEEPNf68FEDIs6W@bq9kobzjk9mzttjmsccr-mysql.services.clever-cloud.com:3306/bq9kobzjk9mzttjmsccr

# Groq API Key (Already provided)
GROQ_API_KEY=YOUR_GROQ_API_KEY_HERE

# CORS Configuration
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5000

# Server Configuration
HOST=0.0.0.0
PORT=5000
```

### Step 4: Initialize Database

```bash
# This creates all tables automatically
python3 app.py
```

The database tables will be created on first run. Or manually:

```bash
python3 -c "from app import app, db; app.app_context().push(); db.create_all()"
```

### Step 5: Run Flask Server

```bash
# Development mode (with auto-reload)
python3 app.py

# Production mode
gunicorn --bind 0.0.0.0:5000 --workers 4 app:app
```

**Backend is now running at** `http://localhost:5000`

---

## 🎨 FRONTEND SETUP (React)

### Step 1: Create React App

**Option A: Using Vite (Recommended - Faster)**

```bash
npm create vite@latest career-coach -- --template react
cd career-coach
npm install
```

**Option B: Using Create React App**

```bash
npx create-react-app career-coach
cd career-coach
```

### Step 2: Copy Project Files

```bash
# Copy React component
cp ../StrangerThingsCareerCoach.jsx src/App.jsx

# Copy stylesheet
cp ../StrangerThingsCareerCoach.css src/App.css

# Copy package.json (optional, if using custom setup)
# cp ../package.json .
```

### Step 3: Install Additional Dependencies

If not already installed:

```bash
npm install axios
```

### Step 4: Configure API URL

Create `.env.local` in the frontend directory:

```env
REACT_APP_API_URL=http://localhost:5000/api
```

Or edit `StrangerThingsCareerCoach.jsx` and update:

```javascript
const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';
```

### Step 5: Run Development Server

```bash
npm start
```

**Frontend is now running at** `http://localhost:3000`

---

## ✅ VERIFICATION CHECKLIST

### Backend Verification

```bash
# Test API endpoint
curl http://localhost:5000/api/realities
# Should return error about missing authorization (expected)

# Test database connection
mysql -h bq9kobzjk9mzttjmsccr-mysql.services.clever-cloud.com \
  -u ub6uo2mwatfwfpys \
  -p Vmr7eKEEPNf68FEDIs6W \
  bq9kobzjk9mzttjmsccr

# Check tables
SHOW TABLES;
```

### Frontend Verification

1. Open http://localhost:3000 in browser
2. You should see the dark "Stranger Things" themed interface
3. Registration form should be visible
4. Click on logo to see the glitch effect

---

## 🚀 QUICK TEST

### 1. Register a User

```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@christ.edu",
    "username": "testuser",
    "password": "Test123!",
    "name": "Test Student",
    "cgpa": 3.8
  }'
```

Response:
```json
{
  "message": "User created successfully",
  "access_token": "eyJ0eXAi...",
  "user": {
    "id": "...",
    "email": "test@christ.edu",
    "username": "testuser",
    "name": "Test Student"
  }
}
```

### 2. Login

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@christ.edu",
    "password": "Test123!"
  }'
```

### 3. Create a Reality

```bash
TOKEN="<your-access-token-from-login>"

curl -X POST http://localhost:5000/api/realities \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Software Engineer Path",
    "description": "Full-stack development focus",
    "target_roles": ["Software Engineer", "Full Stack Developer"],
    "companies": ["Google", "Microsoft", "Amazon"]
  }'
```

### 4. Test in Browser

1. Go to http://localhost:3000
2. Register with test credentials
3. Create a career reality
4. Fork it to create alternative path
5. Compare the two paths
6. Get AI analysis on career path
7. Try merging paths

---

## 📋 DEPENDENCY BREAKDOWN

### Core Dependencies

**Flask (2.3.3)**
- Lightweight web framework
- Routing and request handling
- JSON response support

**SQLAlchemy (2.0.21)**
- ORM for database operations
- Prevents SQL injection
- Supports JSON fields

**Flask-SQLAlchemy (3.0.5)**
- SQLAlchemy integration with Flask
- Database session management

**Flask-JWT-Extended (4.5.2)**
- JWT token generation
- Token validation middleware
- Claims management

**PyMySQL (1.1.0)**
- Pure Python MySQL driver
- No external dependencies
- Thread-safe

### Security Dependencies

**werkzeug (2.3.7)**
- Password hashing (PBKDF2)
- WSGI utilities
- Security headers

**cryptography (41.0.3)**
- Encryption support
- TLS/SSL support
- Key derivation

### AI Integration

**groq (0.4.2)**
- Groq API client
- Models support
- Streaming support

### Utilities

**python-dotenv (1.0.0)**
- Load environment variables from .env
- Development convenience

**gunicorn (21.2.0)**
- Production WSGI server
- Multi-worker support
- Zero-downtime reloads

---

## 🐛 TROUBLESHOOTING

### Python Virtual Environment Issues

```bash
# If venv activation fails
python3 -m venv venv --upgrade-deps

# On Windows, use:
py -3 -m venv venv
venv\Scripts\activate
```

### Module Not Found Errors

```bash
# Reinstall all dependencies
pip install --upgrade pip
pip install --force-reinstall -r requirements.txt

# Check installed packages
pip list
```

### Database Connection Issues

```bash
# Test MySQL connection directly
mysql -h bq9kobzjk9mzttjmsccr-mysql.services.clever-cloud.com \
  -u ub6uo2mwatfwfpys \
  -pVmr7eKEEPNf68FEDIs6W \
  bq9kobzjk9mzttjmsccr

# From Python
python3 -c "
import pymysql
conn = pymysql.connect(
    host='bq9kobzjk9mzttjmsccr-mysql.services.clever-cloud.com',
    user='ub6uo2mwatfwfpys',
    password='Vmr7eKEEPNf68FEDIs6W',
    database='bq9kobzjk9mzttjmsccr'
)
print('Connection successful!')
conn.close()
"
```

### CORS Errors in Browser

```javascript
// Check browser console for CORS errors
// Make sure API_BASE is correct in React

const API_BASE = 'http://localhost:5000/api';
// Not https, not wrong port, not wrong host
```

### Port Already in Use

```bash
# Find process using port 5000
lsof -i :5000  # macOS/Linux
netstat -ano | findstr :5000  # Windows

# Kill process
kill -9 <PID>  # macOS/Linux
taskkill /PID <PID> /F  # Windows
```

---

## 📦 INSTALLING SPECIFIC PACKAGES

If you need to add more packages later:

```bash
# Install single package
pip install package-name

# Install with specific version
pip install package-name==1.2.3

# Install from requirements file
pip install -r requirements.txt

# Upgrade all packages
pip install --upgrade -r requirements.txt

# Save current environment
pip freeze > requirements.txt
```

---

## 🔄 UPDATING DEPENDENCIES

To update all packages to latest versions:

```bash
# Update individual package
pip install --upgrade flask

# Update all packages
pip install --upgrade -r requirements.txt

# Check for outdated packages
pip list --outdated
```

---

## 🚢 PRODUCTION DEPLOYMENT

### Using Gunicorn

```bash
# Install gunicorn (already in requirements.txt)
pip install gunicorn

# Run with multiple workers
gunicorn --bind 0.0.0.0:8000 --workers 4 --timeout 120 app:app

# With additional options
gunicorn \
  --bind 0.0.0.0:8000 \
  --workers 4 \
  --worker-class sync \
  --timeout 120 \
  --access-logfile - \
  --error-logfile - \
  app:app
```

### Clever Cloud Deployment

```bash
# Install Clever CLI
npm install -g clever-tools

# Login
clever login

# Create app
clever create --type python3 career-coach

# Add MySQL addon
clever addon create mysql-addon mysql

# Deploy
git push clever main
```

---

## 📚 ADDITIONAL RESOURCES

### Documentation
- Flask: https://flask.palletsprojects.com/
- SQLAlchemy: https://www.sqlalchemy.org/
- Groq API: https://console.groq.com/docs
- JWT: https://jwt.io/

### Databases
- MySQL: https://dev.mysql.com/
- PyMySQL: https://pymysql.readthedocs.io/

### Deployment
- Clever Cloud: https://www.clever-cloud.com/
- Gunicorn: https://gunicorn.org/

---

## ✅ YOU'RE ALL SET!

Your Stranger Things Career Coach is now ready for:
- ✅ Local development
- ✅ Testing and QA
- ✅ Production deployment
- ✅ Scaling

**Need help?** Refer to the other documentation files:
- `README.md` - Feature overview
- `DEPLOYMENT_GUIDE.md` - Production setup
- `ARCHITECTURE.md` - System design

Happy coding! 🔮

---

**Last Updated**: February 7, 2025
**Version**: 1.0.0
