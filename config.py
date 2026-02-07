"""
Advanced Configuration and Utility Functions
for Stranger Things Career Coach
"""

import os
from datetime import timedelta
from functools import wraps
from flask import jsonify, request

class Config:
    """Production configuration"""
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'mysql+pymysql://ub6uo2mwatfwfpys:Vmr7eKEEPNf68FEDIs6W@bq9kobzjk9mzttjmsccr-mysql.services.clever-cloud.com:3306/bq9kobzjk9mzttjmsccr'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.getenv('JWT_SECRET', 'stranger-things-secret-key-2024')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=30)
    
    # CORS Configuration
    CORS_ORIGINS = os.getenv('CORS_ALLOWED_ORIGINS', 'http://localhost:3000,http://localhost:5000').split(',')
    
    # Rate Limiting
    RATELIMIT_ENABLED = True
    RATELIMIT_DEFAULT = "100/hour"
    RATELIMIT_AUTH = "20/hour"
    
    # Session Configuration
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    SQLALCHEMY_ECHO = True
    SESSION_COOKIE_SECURE = False


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'


# ============================================
# RATE LIMITING DECORATOR
# ============================================

class RateLimiter:
    """Simple in-memory rate limiter"""
    def __init__(self):
        self.requests = {}
    
    def is_allowed(self, key, limit, window_seconds=3600):
        import time
        now = time.time()
        
        if key not in self.requests:
            self.requests[key] = []
        
        # Clean old requests
        self.requests[key] = [req_time for req_time in self.requests[key] 
                             if now - req_time < window_seconds]
        
        if len(self.requests[key]) < limit:
            self.requests[key].append(now)
            return True
        return False


rate_limiter = RateLimiter()


def rate_limit(limit=100, window=3600):
    """Rate limiting decorator"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Get client IP
            client_ip = request.remote_addr or request.headers.get('X-Forwarded-For', 'unknown')
            key = f"{f.__name__}:{client_ip}"
            
            if not rate_limiter.is_allowed(key, limit, window):
                return jsonify({'error': 'Rate limit exceeded'}), 429
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


# ============================================
# VALIDATION UTILITIES
# ============================================

def validate_email(email):
    """Validate email format"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_password(password):
    """Validate password strength"""
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    if not any(c.isupper() for c in password):
        return False, "Password must contain uppercase letter"
    if not any(c.isdigit() for c in password):
        return False, "Password must contain digit"
    return True, "Valid"


def sanitize_input(text):
    """Sanitize user input"""
    if not isinstance(text, str):
        return text
    
    # Remove potentially dangerous characters
    dangerous_chars = ['<', '>', '"', "'", '&']
    for char in dangerous_chars:
        text = text.replace(char, '')
    
    return text.strip()


# ============================================
# RESPONSE FORMATTING
# ============================================

def success_response(data, message="Success", status_code=200):
    """Standardized success response"""
    return jsonify({
        'status': 'success',
        'message': message,
        'data': data
    }), status_code


def error_response(error, status_code=400):
    """Standardized error response"""
    return jsonify({
        'status': 'error',
        'message': error
    }), status_code


# ============================================
# DATA PROCESSING UTILITIES
# ============================================

def calculate_plan_feasibility(reality):
    """
    Calculate feasibility score for a career plan (0-100)
    Based on:
    - Skill completeness
    - Time alignment
    - Role-company matching
    """
    score = 50  # Base score
    
    # Check skills
    if reality.skills:
        if reality.skills.get('technical'):
            score += 15
        if reality.skills.get('soft_skills'):
            score += 10
        if reality.skills.get('certifications'):
            score += 10
    
    # Check academic metrics
    if reality.academic_metrics and reality.academic_metrics.get('cgpa', 0) >= 3.0:
        score += 15
    
    # Check goal alignment
    if reality.target_roles and reality.companies:
        score += min(20, len(reality.target_roles) * 2)
    
    return min(100, score)


def detect_skill_gaps(reality):
    """
    Detect missing skills for target roles
    Returns list of recommendations
    """
    common_role_skills = {
        'Software Engineer': ['Data Structures', 'System Design', 'Algorithms', 'Git'],
        'Data Scientist': ['Python', 'Machine Learning', 'Statistics', 'SQL', 'Deep Learning'],
        'Product Manager': ['Product Strategy', 'User Research', 'Analytics', 'Leadership'],
        'Full Stack Developer': ['Frontend', 'Backend', 'Database', 'DevOps'],
        'Data Analyst': ['SQL', 'Python', 'Tableau', 'Statistics', 'Excel'],
    }
    
    gaps = []
    current_skills = set(reality.skills.get('technical', []) if reality.skills else [])
    
    for role in reality.target_roles or []:
        required = set(common_role_skills.get(role, []))
        missing = required - current_skills
        
        if missing:
            gaps.append({
                'role': role,
                'missing_skills': list(missing),
                'priority': 'high' if len(missing) > 3 else 'medium'
            })
    
    return gaps


def calculate_timeline_estimate(reality):
    """
    Estimate timeline in weeks to reach placement readiness
    Based on current skills and target roles
    """
    base_weeks = 8  # Minimum
    
    # Add based on skills to develop
    if reality.skills:
        technical_count = len(reality.skills.get('technical', []))
        if technical_count < 5:
            base_weeks += (5 - technical_count) * 2
        if not reality.skills.get('soft_skills'):
            base_weeks += 2
    
    # Add for interview preparation
    base_weeks += 4
    
    return min(base_weeks, 52)  # Maximum 1 year


# ============================================
# GROQ AI HELPER UTILITIES
# ============================================

def build_career_analysis_prompt(reality):
    """Build detailed prompt for Groq AI career analysis"""
    return f"""
    Analyze this student's career development plan comprehensively:
    
    CAREER PATH: {reality.name}
    DESCRIPTION: {reality.description or 'Not specified'}
    
    TARGET ROLES:
    {', '.join(reality.target_roles) if reality.target_roles else 'Not specified'}
    
    TARGET COMPANIES:
    {', '.join(reality.companies) if reality.companies else 'Not specified'}
    
    CURRENT SKILLS:
    Technical: {', '.join(reality.skills.get('technical', [])) if reality.skills else 'Not specified'}
    Soft Skills: {', '.join(reality.skills.get('soft_skills', [])) if reality.skills else 'Not specified'}
    Certifications: {', '.join(reality.skills.get('certifications', [])) if reality.skills else 'Not specified'}
    
    ACADEMIC METRICS:
    CGPA: {reality.academic_metrics.get('cgpa', 'Not specified') if reality.academic_metrics else 'Not specified'}
    
    Provide analysis in this format:
    1. FEASIBILITY SCORE (0-100%)
    2. STRENGTHS (top 3 advantages of this path)
    3. RISKS (top 3 potential challenges)
    4. PRIORITY ACTIONS (top 3 immediate next steps)
    5. TIMELINE ESTIMATE (in months to reach placement-ready)
    6. SUCCESS PROBABILITY (optimistic, realistic, pessimistic scenarios)
    
    Be encouraging but realistic. Focus on actionable insights.
    """


def build_interview_prep_prompt(reality):
    """Build prompt for interview preparation guide"""
    roles = ', '.join(reality.target_roles) if reality.target_roles else 'Software Engineer'
    companies = ', '.join(reality.companies) if reality.companies else 'Tech Companies'
    
    return f"""
    Create a comprehensive 8-week interview preparation plan for:
    
    TARGET ROLES: {roles}
    TARGET COMPANIES: {companies}
    
    Provide:
    1. TECHNICAL ROUND PREPARATION
       - Top 5 most common questions with sample answers
       - Key concepts to master
       - Practice resources
    
    2. BEHAVIORAL ROUND
       - STAR method examples (3 scenarios)
       - Common HR questions
       - Company-specific culture fit tips
    
    3. CODING PREPARATION
       - Data structures to focus on
       - Algorithm patterns
       - Practice problems (with difficulty levels)
    
    4. 8-WEEK STUDY SCHEDULE
       - Week-by-week breakdown
       - Daily time requirements
       - Milestones
    
    5. FINAL TIPS
       - Day-before checklist
       - During-interview confidence tips
       - Post-interview follow-up
    
    Make it specific, actionable, and motivating.
    """


# ============================================
# LOGGING UTILITIES
# ============================================

import logging
from logging.handlers import RotatingFileHandler

def setup_logging(app):
    """Configure application logging"""
    if not app.debug:
        file_handler = RotatingFileHandler('logs/career_coach.log', maxBytes=10240, backupCount=10)
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)
        app.logger.setLevel(logging.INFO)
        app.logger.info('Stranger Things Career Coach startup')


# ============================================
# DATABASE HELPER FUNCTIONS
# ============================================

def get_user_realities_tree(user_id, db):
    """Get hierarchical tree of user's realities"""
    from app import Reality
    
    realities = Reality.query.filter_by(user_id=user_id).all()
    root_realities = [r for r in realities if r.parent_id is None]
    
    def build_tree(reality):
        return {
            'id': reality.id,
            'name': reality.name,
            'created_at': reality.created_at.isoformat(),
            'children': [build_tree(child) for child in reality.children]
        }
    
    return [build_tree(r) for r in root_realities]


def cleanup_old_snapshots(reality_id, keep_count=10, db=None):
    """Keep only the last N snapshots for storage optimization"""
    from app import Snapshot
    
    snapshots = Snapshot.query.filter_by(reality_id=reality_id)\
        .order_by(Snapshot.created_at.desc()).all()
    
    if len(snapshots) > keep_count:
        for snapshot in snapshots[keep_count:]:
            db.session.delete(snapshot)
        db.session.commit()


# ============================================
# EXPORT UTILITIES
# ============================================

def export_reality_to_json(reality):
    """Export reality data as JSON"""
    return {
        'id': reality.id,
        'name': reality.name,
        'description': reality.description,
        'created_at': reality.created_at.isoformat(),
        'last_modified': reality.last_modified.isoformat(),
        'resume_data': reality.resume_data,
        'skills': reality.skills,
        'academic_metrics': reality.academic_metrics,
        'target_roles': reality.target_roles,
        'companies': reality.companies,
        'learning_roadmap': reality.learning_roadmap,
        'interview_prep': reality.interview_prep,
        'snapshots_count': len(reality.snapshots),
        'children_count': len(reality.children)
    }


def export_reality_to_markdown(reality):
    """Export reality as markdown resume"""
    md = f"""# {reality.name}

## Objective
{reality.description or 'Career advancement in target roles'}

## Target Roles
{', '.join(reality.target_roles) if reality.target_roles else 'TBD'}

## Target Companies
{', '.join(reality.companies) if reality.companies else 'TBD'}

## Technical Skills
{', '.join(reality.skills.get('technical', []) if reality.skills else []) or 'TBD'}

## Soft Skills
{', '.join(reality.skills.get('soft_skills', []) if reality.skills else []) or 'TBD'}

## Certifications
{', '.join(reality.skills.get('certifications', []) if reality.skills else []) or 'TBD'}

## Academic Performance
CGPA: {reality.academic_metrics.get('cgpa', 'TBD') if reality.academic_metrics else 'TBD'}

## Learning Roadmap
{chr(10).join(f'- {item}' for item in (reality.learning_roadmap or [])) or '- To be defined'}

---
*Generated from Stranger Things Career Coach*
*Created: {reality.created_at.strftime('%Y-%m-%d')}*
"""
    return md
