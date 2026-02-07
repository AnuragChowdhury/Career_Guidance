# 🔮 STRANGER THINGS CAREER COACH - DEPLOYMENT GUIDE

## Project Overview

This is a full-stack "parallel realities" career guidance platform where students can:
- **Fork career paths** into multiple branches
- **Compare different realities** to understand divergences
- **Merge strategies** intelligently combining the best elements
- **Rollback timelines** safely to previous states
- **Get AI coaching** using Groq API for personalized guidance

Theme: Inspired by Stranger Things with dark "Upside Down" aesthetic, glitch effects, and neon styling.

---

## Architecture

```
Frontend (React)
    ↓
React Component with Stranger Things Styling
    ↓
Backend API (Flask)
    ↓
MySQL Database (Clever Cloud)
+ Groq AI Integration
```

### Tech Stack
- **Frontend**: React (JSX) with CSS3 animations
- **Backend**: Python Flask with SQLAlchemy ORM
- **Database**: MySQL (Clever Cloud)
- **AI**: Groq API (mixtral-8x7b-32768)
- **Auth**: JWT tokens

---

## Step 1: Backend Setup

### 1.1 Install Dependencies

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### 1.2 Environment Configuration

Create a `.env` file in the root directory:

```env
FLASK_ENV=production
JWT_SECRET=your-secret-key-change-this
GROQ_API_KEY=YOUR_GROQ_API_KEY_HERE

# Database (Already provided from Clever Cloud)
MYSQL_ADDON_HOST=bq9kobzjk9mzttjmsccr-mysql.services.clever-cloud.com
MYSQL_ADDON_DB=bq9kobzjk9mzttjmsccr
MYSQL_ADDON_USER=ub6uo2mwatfwfpys
MYSQL_ADDON_PORT=3306
MYSQL_ADDON_PASSWORD=Vmr7eKEEPNf68FEDIs6W
```

### 1.3 Initialize Database

```bash
# The app.py creates tables automatically on first run
# Or manually:
python3 -c "from app import app, db; app.app_context().push(); db.create_all()"
```

### 1.4 Run Flask Server

```bash
python3 app.py
# Server will start at http://localhost:5000
```

---

## Step 2: Frontend Setup

### 2.1 Create React App

```bash
# Create a new React project
npx create-react-app career-coach
cd career-coach

# Or use Vite for faster setup:
npm create vite@latest career-coach -- --template react
cd career-coach
npm install
```

### 2.2 Replace Files

Copy the provided files into your React project:

```bash
# Replace src/App.jsx with StrangerThingsCareerCoach.jsx
cp StrangerThingsCareerCoach.jsx src/App.jsx

# Replace src/App.css with StrangerThingsCareerCoach.css
cp StrangerThingsCareerCoach.css src/App.css
```

### 2.3 Install Additional Dependencies

```bash
npm install axios
# Note: No external libraries needed for core functionality
# Pure React + CSS
```

### 2.4 Configure API Base URL

Update the API_BASE in StrangerThingsCareerCoach.jsx:

```javascript
const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';
```

Create `.env.local`:

```env
REACT_APP_API_URL=http://localhost:5000/api
```

### 2.5 Run Frontend

```bash
npm start
# Opens at http://localhost:3000
```

---

## Step 3: Clever Cloud Deployment

### 3.1 Backend Deployment (Python/Flask)

#### Prerequisites:
- Clever Cloud account
- Git installed
- Clever Tools CLI installed

#### Steps:

```bash
# Install Clever CLI
npm install -g clever-tools

# Login
clever login

# Create Flask app on Clever Cloud
clever create --type python3 your-app-name

# Add environment variables
clever env set GROQ_API_KEY "YOUR_GROQ_API_KEY_HERE"
clever env set JWT_SECRET "your-secure-secret-key"
clever env set FLASK_ENV production

# Add MySQL add-on
clever addon create mysql-addon mysql

# Get database credentials (already provided):
# MYSQL_ADDON_HOST, MYSQL_ADDON_USER, etc.

# Deploy
git push clever main
```

#### Create `Procfile`:

```
web: gunicorn app:app
```

#### Update `requirements.txt` to include:

```
gunicorn==21.2.0
```

### 3.2 Frontend Deployment (React)

#### Option A: Vercel (Recommended)

```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
vercel --prod

# Set environment variable
vercel env add REACT_APP_API_URL https://your-backend.cleverapps.io/api
```

#### Option B: Netlify

```bash
npm install -g netlify-cli
netlify deploy --prod --dir=build
```

#### Option C: Clever Cloud (Static)

```bash
# Build React
npm run build

# Create static site on Clever Cloud
clever create --type static-console your-app-name

# Deploy
clever deploy
```

---

## Step 4: Testing

### 4.1 API Testing

Use Postman or cURL:

```bash
# Register user
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@christ.edu",
    "username": "john_doe",
    "password": "secure123",
    "name": "John Doe",
    "cgpa": 3.8
  }'

# Login
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@christ.edu",
    "password": "secure123"
  }'

# Create reality (use token from login)
curl -X POST http://localhost:5000/api/realities \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Software Engineer Path",
    "description": "Focus on full-stack development",
    "target_roles": ["Software Engineer", "Full Stack Developer"],
    "companies": ["Google", "Microsoft", "Amazon"]
  }'
```

### 4.2 Frontend Testing

1. Open http://localhost:3000
2. Create account or login
3. Create a reality
4. Test forking, comparing, and AI analysis features

---

## Step 5: Key Features & Usage

### Reality Management

**Create Reality**
- Initialize a new career path with target roles and companies
- Stores resume, skills, academic metrics, learning roadmap

**Fork Reality**
- Creates an independent branch from existing reality
- Preserves parent-child relationships (like Git)
- All data is deep-copied

**Compare Realities**
- Analyze differences between two paths
- Identifies divergences in skills, roles, companies
- Shows common ground for potential merging

**Merge Realities**
- Intelligently combines elements from multiple paths
- Removes duplicates, preserves coherence
- Creates new consolidated reality

**Rollback**
- Restore to any previous snapshot
- Creates backup before rollback
- Preserves all history

### AI Coaching (Groq Integration)

**Career Path Analysis**
```
POST /api/coaching/analyze-path/{reality_id}
```
- Feasibility assessment (0-100%)
- Key strengths and risks
- Prioritized next steps
- Timeline estimate

**Interview Preparation**
```
GET /api/coaching/interview-prep/{reality_id}
```
- Top 5 likely questions with answers
- Technical prep focus areas
- STAR behavioral examples
- 8-week preparation schedule

**Conflict Resolution**
```
POST /api/coaching/resolve-conflicts/{reality_id}
```
- Analyzes plan inconsistencies
- Proposes resolution strategies
- Provides implementation roadmap

---

## Step 6: Database Schema

### Users Table
```sql
CREATE TABLE users (
  id VARCHAR(36) PRIMARY KEY,
  email VARCHAR(120) UNIQUE,
  username VARCHAR(80) UNIQUE,
  password VARCHAR(200),
  name VARCHAR(120),
  cgpa FLOAT,
  created_at DATETIME
);
```

### Realities Table
```sql
CREATE TABLE realities (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) FOREIGN KEY,
  name VARCHAR(200),
  description TEXT,
  parent_id VARCHAR(36) FOREIGN KEY (self-reference),
  resume_data JSON,
  skills JSON,
  academic_metrics JSON,
  target_roles JSON,
  companies JSON,
  learning_roadmap JSON,
  interview_prep JSON,
  created_at DATETIME,
  last_modified DATETIME,
  is_active BOOLEAN
);
```

### Snapshots Table (for rollback)
```sql
CREATE TABLE snapshots (
  id VARCHAR(36) PRIMARY KEY,
  reality_id VARCHAR(36) FOREIGN KEY,
  state_data JSON,
  created_at DATETIME,
  description VARCHAR(200)
);
```

---

## Step 7: Styling & Customization

### Stranger Things Theme Elements

1. **Color Palette**
   - Primary Pink: `#ff006e`
   - Cyan Blue: `#00f5ff`
   - Electric Yellow: `#ffbe0b`
   - Dark Background: `#0a0e27`

2. **Animations**
   - Glitch text effect
   - Cyan scan line glow
   - Smooth transitions
   - Float animations

3. **Typography**
   - Monospace fonts (Courier New)
   - Letter-spacing for that 80s vibe
   - All-caps text in headers

### Customizing Colors

Edit `:root` variables in CSS:

```css
:root {
  --color-primary: #ff006e;      /* Change for different theme */
  --color-secondary: #00f5ff;    /* Cyan glow */
  --color-accent: #ffbe0b;       /* Yellow highlights */
}
```

---

## Step 8: Performance Optimization

### Backend
- Connection pooling for MySQL
- JWT caching
- Query optimization with indexes
- Gzip compression

### Frontend
- Code splitting with React.lazy()
- Image optimization
- CSS minification
- LocalStorage for auth tokens

### Database
```sql
CREATE INDEX idx_user_id ON realities(user_id);
CREATE INDEX idx_parent_id ON realities(parent_id);
CREATE INDEX idx_reality_id ON snapshots(reality_id);
```

---

## Step 9: Security Checklist

- [ ] Change JWT_SECRET to a strong random key
- [ ] Enable HTTPS on production
- [ ] Configure CORS properly (not allow all origins)
- [ ] Hash passwords (werkzeug.security handles this)
- [ ] Validate all inputs server-side
- [ ] Use environment variables for secrets
- [ ] Set database user with minimal permissions
- [ ] Enable rate limiting on auth endpoints

---

## Step 10: Troubleshooting

### Database Connection Issues
```bash
# Test connection
mysql -h bq9kobzjk9mzttjmsccr-mysql.services.clever-cloud.com \
  -u ub6uo2mwatfwfpys \
  -p Vmr7eKEEPNf68FEDIs6W
```

### CORS Errors
- Ensure backend is setting proper CORS headers
- Check API_BASE URL in React matches backend

### JWT Token Expired
- Tokens expire in 30 days
- Implement refresh token mechanism

### Groq API Errors
- Verify API key in environment variables
- Check rate limits (20 calls per minute free tier)

---

## Innovation Features for Extra Points

1. **Git-like Version Control**: Full history with snapshots
2. **Parallel Timelines**: Multiple independent career paths
3. **AI Coaching Integration**: Real-time guidance via Groq
4. **Conflict Detection**: Identifies incompatibilities between paths
5. **Intelligent Merging**: Combines paths intelligently
6. **Safe Rollback**: Non-destructive timeline management
7. **Stranger Things Aesthetic**: Unique immersive UI
8. **Full-Stack Architecture**: Complete end-to-end solution

---

## Deployment Checklist

- [ ] Backend running on Clever Cloud
- [ ] Frontend deployed to Vercel/Netlify/Clever Cloud
- [ ] Database accessible from both
- [ ] Groq API key configured
- [ ] CORS properly configured
- [ ] SSL/TLS enabled
- [ ] Environment variables set correctly
- [ ] Database indexes created
- [ ] Monitoring/logging enabled
- [ ] Backup strategy in place

---

## Support & Resources

- **Groq API Docs**: https://console.groq.com/docs
- **Flask Documentation**: https://flask.palletsprojects.com/
- **React Documentation**: https://react.dev/
- **Clever Cloud Docs**: https://developers.clever-cloud.com/
- **MySQL Docs**: https://dev.mysql.com/

---

## Next Steps for Development

1. Add password reset functionality
2. Implement real-time notifications
3. Add collaborative features (team planning)
4. Integrate with LinkedIn/GitHub for profile data
5. Add more sophisticated AI models
6. Create mobile app (React Native)
7. Add analytics dashboard
8. Implement study group features

---

**Created for Christ University Hackathon 2024**
**Theme: Stranger Things - Career Guidance in the Upside Down**
