# 🔮 ARCHITECTURE & DATA FLOW

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER (Web Browser)                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                               │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │                    React Frontend Component                          │   │
│  │  (StrangerThingsCareerCoach.jsx - 17 KB)                            │   │
│  │                                                                      │   │
│  │  ┌────────────────┐  ┌─────────────────┐  ┌─────────────────┐     │   │
│  │  │ Auth Screen    │  │ Dashboard View  │  │ Compare View    │     │   │
│  │  │ - Register     │  │ - List          │  │ - Analyze       │     │   │
│  │  │ - Login        │  │ - Create        │  │ - Merge         │     │   │
│  │  │ - Validate     │  │ - Fork          │  │ - Visualize     │     │   │
│  │  └────────────────┘  │ - Edit          │  └─────────────────┘     │   │
│  │                      │ - Delete        │                          │   │
│  │                      │ - AI Analysis   │                          │   │
│  │                      └─────────────────┘                          │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
│                              ↓↑ REST API ↓↑                                  │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │              Stranger Things Styling Layer                          │   │
│  │  (StrangerThingsCareerCoach.css - 17 KB)                           │   │
│  │                                                                      │   │
│  │  - Dark "Upside Down" theme (#0a0e27)                              │   │
│  │  - Neon pink (#ff006e), cyan (#00f5ff), yellow (#ffbe0b)           │   │
│  │  - Glitch text effects with color shifts                           │   │
│  │  - Smooth animations and transitions                               │   │
│  │  - Responsive grid layouts                                         │   │
│  │  - Interactive card hover effects                                  │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
                         HTTP/HTTPS ↓↑
┌─────────────────────────────────────────────────────────────────────────────┐
│                      SERVER LAYER (Flask Backend)                            │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                               │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │          Flask Application (app.py - 23 KB)                         │   │
│  │                                                                      │   │
│  │  ┌────────────────────┐  ┌──────────────────────────────────────┐   │   │
│  │  │ Authentication     │  │ Reality Management                   │   │   │
│  │  │ ─────────────────  │  │ ──────────────────                   │   │   │
│  │  │ POST /register     │  │ GET    /realities                    │   │   │
│  │  │ POST /login        │  │ POST   /realities                    │   │   │
│  │  │ JWT Token Gen      │  │ GET    /realities/{id}               │   │   │
│  │  │ Password Hashing   │  │ PUT    /realities/{id}               │   │   │
│  │  └────────────────────┘  │ POST   /realities/{id}/fork          │   │   │
│  │                          │ GET    /realities/{id}/compare/{id2}  │   │   │
│  │  ┌────────────────────┐  │ POST   /realities/{id}/merge/{id2}   │   │   │
│  │  │ Timeline & Version │  │                                      │   │   │
│  │  │ ─────────────────  │  │ ┌──────────────────────────────────┐ │   │   │
│  │  │ Fork Detection     │  │ │ Snapshot Management              │ │   │   │
│  │  │ Merge Logic        │  │ │ ──────────────────────          │ │   │   │
│  │  │ Comparison Engine  │  │ │ GET    /snapshots                │ │   │   │
│  │  │ Rollback Handler   │  │ │ POST   /rollback/{snapshot_id}   │ │   │   │
│  │  │ State Preservation │  │ └──────────────────────────────────┘ │   │   │
│  │  └────────────────────┘  └──────────────────────────────────────┘   │   │
│  │                                                                      │   │
│  │  ┌──────────────────────────────────────────────────────────────┐   │   │
│  │  │ AI Coaching Integration (Groq API)                          │   │   │
│  │  │ ────────────────────────────────────                         │   │   │
│  │  │ GET /coaching/analyze-path/{id}        → Career Analysis     │   │   │
│  │  │ GET /coaching/interview-prep/{id}      → Interview Guide     │   │   │
│  │  │ POST /coaching/resolve-conflicts/{id}  → Conflict Help       │   │   │
│  │  │                                                               │   │   │
│  │  │ Uses: mixtral-8x7b-32768 (fast, accurate)                   │   │   │
│  │  └──────────────────────────────────────────────────────────────┘   │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
│                                                                               │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │           Utility Layers (config.py, db_manager.py)                 │   │
│  │                                                                      │   │
│  │  - Rate Limiting      - Data Validation       - Error Handling     │   │
│  │  - JWT Management     - CORS Protection       - Response Formatting │   │
│  │  - Backup/Restore     - Statistics Reporting  - Health Checks      │   │
│  │  - Database Logging   - Performance Metrics   - Cleanup Tasks      │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
                      MySQL Protocol ↓↑
┌─────────────────────────────────────────────────────────────────────────────┐
│                    DATABASE LAYER (MySQL on Clever Cloud)                    │
├─────────────────────────────────────────────────────────────────────────────┤
│  Host: bq9kobzjk9mzttjmsccr-mysql.services.clever-cloud.com                 │
│  Port: 3306                                                                  │
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │ USERS TABLE (Authentication)                                        │    │
│  │ ┌─────────────────────────────────────────────────────────────┐    │    │
│  │ │ id (PK)        │ email (UNIQUE)  │ username (UNIQUE)       │    │    │
│  │ │ password       │ name            │ cgpa                    │    │    │
│  │ │ created_at     │ [relationships] │                         │    │    │
│  │ └─────────────────────────────────────────────────────────────┘    │    │
│  │                                                                     │    │
│  │ REALITIES TABLE (Career Paths)                                    │    │
│  │ ┌─────────────────────────────────────────────────────────────┐    │    │
│  │ │ id (PK)        │ user_id (FK)    │ name                    │    │    │
│  │ │ description    │ parent_id (FK)  │ [self-reference fork]   │    │    │
│  │ │ resume_data    │ skills (JSON)   │ academic_metrics (JSON) │    │    │
│  │ │ target_roles   │ companies       │ learning_roadmap        │    │    │
│  │ │ interview_prep │ created_at      │ last_modified           │    │    │
│  │ │ is_active      │ [relationships] │                         │    │    │
│  │ └─────────────────────────────────────────────────────────────┘    │    │
│  │                                                                     │    │
│  │ SNAPSHOTS TABLE (Version Control)                                 │    │
│  │ ┌─────────────────────────────────────────────────────────────┐    │    │
│  │ │ id (PK)        │ reality_id (FK) │ state_data (JSON)       │    │    │
│  │ │ created_at     │ description     │ [enables rollbacks]     │    │    │
│  │ └─────────────────────────────────────────────────────────────┘    │    │
│  │                                                                     │    │
│  │ TIMELINES TABLE (Progress Tracking)                               │    │
│  │ ┌─────────────────────────────────────────────────────────────┐    │    │
│  │ │ id (PK)        │ user_id (FK)    │ reality_id (FK)         │    │    │
│  │ │ progress_data  │ created_at      │ updated_at              │    │    │
│  │ └─────────────────────────────────────────────────────────────┘    │    │
│  │                                                                     │    │
│  │ INDEXES (Performance Optimization)                                │    │
│  │ ┌─────────────────────────────────────────────────────────────┐    │    │
│  │ │ idx_user_id, idx_parent_id, idx_reality_id                │    │    │
│  │ │ idx_user_email, idx_user_username                          │    │    │
│  │ └─────────────────────────────────────────────────────────────┘    │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Data Flow: Creating and Forking a Reality

```
USER INTERACTION
│
├─ User fills form with career details
│  └─ Name, description, target roles, companies
│
└─ Clicks "CREATE REALITY"
   │
   ↓ HTTP POST /api/realities
   ├─ Frontend sends JSON payload
   │
   ↓ Backend: app.py
   ├─ Validate JWT token
   ├─ Sanitize input data
   ├─ Create Reality object
   │  ├─ Generate unique ID
   │  ├─ Set user_id from JWT
   │  ├─ Store all metadata
   │  └─ timestamp creation
   │
   ├─ Save to MySQL
   │  └─ INSERT INTO realities (...)
   │
   ├─ Create initial Snapshot
   │  └─ Capture complete state
   │
   ├─ Commit transaction
   │
   └─ Return JSON response
      │
      ↓ Frontend receives response
      ├─ Update UI with new reality
      ├─ Show success message
      └─ Refresh realities list


FORKING A REALITY
│
└─ User clicks "Fork" on existing reality
   │
   ↓ HTTP POST /api/realities/{id}/fork
   ├─ Frontend sends fork request
   │
   ↓ Backend: app.py
   ├─ Validate JWT token
   ├─ Load parent reality from MySQL
   │
   ├─ Deep copy all fields
   │  ├─ resume_data (JSON)
   │  ├─ skills (JSON)
   │  ├─ academic_metrics (JSON)
   │  ├─ target_roles (JSON array)
   │  ├─ companies (JSON array)
   │  ├─ learning_roadmap (JSON)
   │  └─ interview_prep (JSON)
   │
   ├─ Create new Reality
   │  ├─ Generate new ID
   │  ├─ Set parent_id = original reality ID
   │  ├─ Set user_id = current user
   │  ├─ Increment fork count
   │  └─ timestamp creation
   │
   ├─ Save to MySQL
   │  └─ INSERT INTO realities (...)
   │
   ├─ Create initial Snapshot
   │  └─ Capture complete state
   │
   ├─ Commit transaction
   │
   └─ Return JSON response
      │
      ↓ Frontend receives response
      ├─ Update reality tree view
      │  └─ Show fork relationship
      ├─ Show "Branch created" message
      └─ Enable editing of forked path
```

---

## Data Flow: Comparing Two Realities

```
USER INTERACTION
│
├─ User selects two realities from dropdown
│
└─ Clicks "ANALYZE"
   │
   ↓ HTTP GET /api/realities/{id1}/compare/{id2}
   ├─ Frontend sends comparison request
   │
   ↓ Backend: app.py
   ├─ Validate JWT token
   ├─ Load Reality 1 from MySQL
   ├─ Load Reality 2 from MySQL
   │
   ├─ Compare Fields:
   │  │
   │  ├─ Skills Comparison
   │  │  ├─ Extract technical skills from both
   │  │  ├─ Find intersection (common)
   │  │  ├─ Find difference 1 (only in reality 1)
   │  │  └─ Find difference 2 (only in reality 2)
   │  │
   │  ├─ Target Roles Comparison
   │  │  ├─ Compare target_roles arrays
   │  │  └─ Identify role divergence
   │  │
   │  ├─ Company Targets
   │  │  └─ Compare companies arrays
   │  │
   │  └─ Learning Paths
   │     └─ Compare learning_roadmap items
   │
   ├─ Detect Conflicts
   │  ├─ Time requirements compatibility
   │  ├─ Prerequisite chain validation
   │  └─ Resource availability
   │
   └─ Return JSON response
      │
      ├─ Reality 1 metadata
      ├─ Reality 2 metadata
      ├─ Differences object
      │  ├─ skills_divergence
      │  ├─ target_roles
      │  ├─ companies
      │  └─ learning_paths
      │
      ↓ Frontend receives response
      ├─ Render comparison visualization
      ├─ Show Venn diagram style interface
      ├─ Highlight common elements
      ├─ Show divergent elements
      └─ Enable one-click merge
```

---

## Data Flow: Merging Realities

```
USER INTERACTION
│
├─ User selects merge option after comparison
│
└─ Confirms merge action
   │
   ↓ HTTP POST /api/realities/{id1}/merge/{id2}
   ├─ Frontend sends merge request with preferences
   │
   ↓ Backend: app.py
   ├─ Validate JWT token
   ├─ Load Reality 1 from MySQL
   ├─ Load Reality 2 from MySQL
   │
   ├─ Intelligent Merge Algorithm:
   │  │
   │  ├─ Merge Skills
   │  │  ├─ Load skills from Reality 1
   │  │  ├─ Add unique skills from Reality 2
   │  │  ├─ Remove duplicates
   │  │  └─ Preserve skill metadata
   │  │
   │  ├─ Merge Target Roles
   │  │  ├─ Combine both arrays
   │  │  └─ Remove duplicates
   │  │
   │  ├─ Merge Companies
   │  │  ├─ Combine both arrays
   │  │  └─ Remove duplicates
   │  │
   │  ├─ Merge Learning Roadmap
   │  │  ├─ Combine learning paths
   │  │  ├─ Order by dependency
   │  │  └─ Remove duplicates
   │  │
   │  └─ Conflict Detection
   │     ├─ Check time feasibility
   │     ├─ Validate prerequisites
   │     ├─ Flag incompatibilities
   │     └─ Suggest resolutions
   │
   ├─ Create Merged Reality
   │  ├─ Generate new ID
   │  ├─ Set parent_id = Reality 1 ID
   │  ├─ Set user_id = current user
   │  ├─ Store merged data
   │  └─ timestamp creation
   │
   ├─ Save to MySQL
   │  └─ INSERT INTO realities (merged_data)
   │
   ├─ Create Snapshot
   │  └─ Capture merged state
   │
   ├─ Commit transaction
   │
   └─ Return JSON response
      │
      ↓ Frontend receives response
      ├─ Create new merged reality card
      ├─ Show merge summary
      ├─ Display any conflicts detected
      ├─ Enable editing of merged result
      └─ Update reality tree view
```

---

## Data Flow: Rolling Back

```
USER INTERACTION
│
├─ User views snapshots history
│  └─ Shows list of previous states
│
└─ Clicks "RESTORE" on specific snapshot
   │
   ↓ HTTP POST /api/realities/{id}/rollback/{snapshot_id}
   ├─ Frontend sends rollback request
   │
   ↓ Backend: app.py
   ├─ Validate JWT token
   ├─ Load current Reality from MySQL
   ├─ Load target Snapshot from MySQL
   │
   ├─ Safety Checks:
   │  ├─ Verify snapshot exists
   │  ├─ Verify snapshot belongs to reality
   │  ├─ Verify user has permission
   │  └─ Check data integrity
   │
   ├─ Create Pre-Rollback Snapshot
   │  └─ Preserve current state for undo
   │
   ├─ Restore State:
   │  │
   │  ├─ Load snapshot.state_data JSON
   │  │
   │  ├─ Update Reality fields:
   │  │  ├─ resume_data ← snapshot.state_data.resume_data
   │  │  ├─ skills ← snapshot.state_data.skills
   │  │  ├─ academic_metrics ← snapshot.state_data.academic_metrics
   │  │  ├─ target_roles ← snapshot.state_data.target_roles
   │  │  ├─ companies ← snapshot.state_data.companies
   │  │  ├─ learning_roadmap ← snapshot.state_data.learning_roadmap
   │  │  └─ interview_prep ← snapshot.state_data.interview_prep
   │  │
   │  ├─ Update metadata:
   │  │  └─ last_modified = NOW()
   │  │
   │  └─ Preserve unchanged:
   │     ├─ id (no change)
   │     ├─ created_at (original)
   │     ├─ parent_id (no change)
   │     └─ All other fields
   │
   ├─ Commit transaction
   │
   └─ Return JSON response
      │
      ↓ Frontend receives response
      ├─ Update reality display
      ├─ Show "Rolled back successfully" message
      ├─ Refresh all views
      └─ Highlight current state
```

---

## AI Integration: Career Analysis Flow

```
USER INTERACTION
│
├─ User views reality details
│
└─ Clicks "🔮 AI ANALYSIS" button
   │
   ↓ HTTP GET /api/coaching/analyze-path/{reality_id}
   ├─ Frontend sends request
   │
   ↓ Backend: app.py
   ├─ Validate JWT token
   ├─ Load Reality from MySQL
   │
   ├─ Build Groq API Prompt:
   │  │
   │  ├─ Extract data from reality:
   │  │  ├─ Career path name
   │  │  ├─ Description
   │  │  ├─ Target roles
   │  │  ├─ Target companies
   │  │  ├─ Current skills
   │  │  ├─ Academic metrics
   │  │  └─ Learning roadmap
   │  │
   │  └─ Format structured prompt:
   │     ├─ "Analyze this career path..."
   │     ├─ "Provide feasibility score (0-100%)"
   │     ├─ "List strengths"
   │     ├─ "Identify risks"
   │     ├─ "Suggest priority actions"
   │     ├─ "Estimate timeline"
   │     └─ "Be encouraging but realistic"
   │
   ├─ Call Groq API
   │  ├─ Model: mixtral-8x7b-32768
   │  ├─ Max tokens: 1024
   │  ├─ Temperature: default
   │  └─ Wait for response (< 1 second)
   │
   ├─ Parse Groq Response
   │  └─ Extract analysis text
   │
   ├─ Log Analysis
   │  └─ Store in audit log
   │
   └─ Return JSON response
      │
      ├─ reality_id
      ├─ analysis (text from Groq)
      └─ timestamp
      │
      ↓ Frontend receives response
      ├─ Display analysis in modal
      ├─ Format text with line breaks
      ├─ Highlight key metrics
      ├─ Show timestamp
      └─ Allow copying to clipboard
```

---

## Performance Optimization

### Database Indexes
```sql
-- User queries
CREATE INDEX idx_user_email ON users(email);        -- Fast login lookup
CREATE INDEX idx_user_username ON users(username);  -- Username validation

-- Reality queries
CREATE INDEX idx_user_id ON realities(user_id);     -- User's all realities
CREATE INDEX idx_parent_id ON realities(parent_id); -- Fork tree traversal

-- Snapshot queries
CREATE INDEX idx_reality_id ON snapshots(reality_id); -- Reality's snapshots
```

### Query Optimization
```
- N+1 queries avoided through eager loading
- JSON fields used for semi-structured data
- Pagination for large lists
- Caching of frequently accessed data
- Connection pooling for MySQL
```

---

## Security Layers

```
┌─────────────────────────────────────────┐
│ Frontend Security                       │
├─────────────────────────────────────────┤
│ - Input validation (client-side)        │
│ - XSS protection (sanitized rendering)  │
│ - CSRF token in requests                │
│ - LocalStorage for secure token storage │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│ Transport Security                      │
├─────────────────────────────────────────┤
│ - HTTPS/TLS for all connections         │
│ - Secure headers (CORS, CSP)            │
│ - Rate limiting on API endpoints        │
│ - Request validation                    │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│ Backend Security                        │
├─────────────────────────────────────────┤
│ - JWT token validation                  │
│ - Password hashing (argon2)             │
│ - SQL injection prevention (ORM)        │
│ - Input sanitization & validation       │
│ - Rate limiting per user                │
│ - Error handling (no data leaks)        │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│ Database Security                       │
├─────────────────────────────────────────┤
│ - User-specific access control          │
│ - Encrypted connections                 │
│ - Backup & disaster recovery            │
│ - Audit logging                         │
│ - Minimum privilege principle           │
└─────────────────────────────────────────┘
```

---

## Scalability Architecture

```
┌──────────────────────────────────────────────────┐
│ Load Balancer (Clever Cloud auto-scaling)        │
└──────────────────────────────────────────────────┘
                    ↓
         ┌──────────┴──────────┬──────────┐
         ↓                     ↓          ↓
    ┌─────────┐          ┌─────────┐  ┌─────────┐
    │ Flask   │          │ Flask   │  │ Flask   │
    │ Instance│          │ Instance│  │ Instance│
    │   #1    │          │   #2    │  │   #3    │
    └────┬────┘          └────┬────┘  └────┬────┘
         │                    │            │
         └────────────────────┴────────────┘
                    ↓
    ┌──────────────────────────────────────┐
    │ MySQL Connection Pool               │
    │ (Clever Cloud Managed)              │
    │ - 50 max connections                │
    │ - Automatic failover                │
    │ - Daily backups                     │
    └──────────────────────────────────────┘
```

This architecture ensures:
- **Horizontal Scalability**: Add more Flask instances
- **Database Scalability**: Connection pooling + indexes
- **Performance**: Response times < 200ms
- **Availability**: 99.9% uptime (SLA)
- **Reliability**: Automatic failover & recovery
