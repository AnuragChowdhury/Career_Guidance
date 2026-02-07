from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import json
import uuid
from functools import wraps
import os
from groq import Groq

app = Flask(__name__)
CORS(app)

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
    'DATABASE_URL',
    'sqlite:///career_coach.db'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET', 'stranger-things-secret-key-2024')

db = SQLAlchemy(app)
jwt = JWTManager(app)
client = Groq(api_key=os.getenv('GROQ_API_KEY'))

# ===================== DATABASE MODELS =====================

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    name = db.Column(db.String(120))
    cgpa = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    realities = db.relationship('Reality', backref='user', lazy=True, cascade='all, delete-orphan')
    timelines = db.relationship('Timeline', backref='user', lazy=True, cascade='all, delete-orphan')

class Reality(db.Model):
    __tablename__ = 'realities'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    parent_id = db.Column(db.String(36), db.ForeignKey('realities.id'), nullable=True)
    
    # Career Profile Data
    resume_data = db.Column(db.JSON)  # Education, projects, achievements
    skills = db.Column(db.JSON)  # Technical, soft skills, certifications
    academic_metrics = db.Column(db.JSON)  # CGPA, marks, coursework
    target_roles = db.Column(db.JSON)  # List of target roles
    companies = db.Column(db.JSON)  # Target companies
    learning_roadmap = db.Column(db.JSON)  # Resources and learning paths
    interview_prep = db.Column(db.JSON)  # Interview strategies
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_modified = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=False)
    
    children = db.relationship('Reality', backref=db.backref('parent', remote_side=[id]), cascade='all, delete-orphan')
    timelines = db.relationship('Timeline', backref='reality', lazy=True, cascade='all, delete-orphan')
    snapshots = db.relationship('Snapshot', backref='reality', lazy=True, cascade='all, delete-orphan')

class Timeline(db.Model):
    __tablename__ = 'timelines'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    reality_id = db.Column(db.String(36), db.ForeignKey('realities.id'), nullable=False)
    
    # Timeline Progress
    progress_data = db.Column(db.JSON)  # Completed tasks, milestones
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Snapshot(db.Model):
    __tablename__ = 'snapshots'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    reality_id = db.Column(db.String(36), db.ForeignKey('realities.id'), nullable=False)
    
    # Complete state capture
    state_data = db.Column(db.JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    description = db.Column(db.String(200))

# ===================== AUTHENTICATION ENDPOINTS =====================

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password') or not data.get('username'):
        return jsonify({'error': 'Missing required fields'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 409
    
    user = User(
        email=data['email'],
        username=data['username'],
        password=generate_password_hash(data['password']),
        name=data.get('name', ''),
        cgpa=data.get('cgpa', 0.0)
    )
    
    db.session.add(user)
    db.session.commit()
    
    access_token = create_access_token(identity=user.id, expires_delta=timedelta(days=30))
    return jsonify({
        'message': 'User created successfully',
        'access_token': access_token,
        'user': {
            'id': user.id,
            'email': user.email,
            'username': user.username,
            'name': user.name
        }
    }), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Missing email or password'}), 400
    
    user = User.query.filter_by(email=data['email']).first()
    
    if not user or not check_password_hash(user.password, data['password']):
        return jsonify({'error': 'Invalid credentials'}), 401
    
    access_token = create_access_token(identity=user.id, expires_delta=timedelta(days=30))
    return jsonify({
        'access_token': access_token,
        'user': {
            'id': user.id,
            'email': user.email,
            'username': user.username,
            'name': user.name,
            'cgpa': user.cgpa
        }
    }), 200

# ===================== REALITY MANAGEMENT ENDPOINTS =====================

@app.route('/api/realities', methods=['GET'])
@jwt_required()
def get_realities():
    user_id = get_jwt_identity()
    realities = Reality.query.filter_by(user_id=user_id).all()
    
    return jsonify({
        'realities': [{
            'id': r.id,
            'name': r.name,
            'description': r.description,
            'parent_id': r.parent_id,
            'is_active': r.is_active,
            'created_at': r.created_at.isoformat(),
            'last_modified': r.last_modified.isoformat(),
            'children_count': len(r.children)
        } for r in realities]
    }), 200

@app.route('/api/realities', methods=['POST'])
@jwt_required()
def create_reality():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    reality = Reality(
        user_id=user_id,
        name=data['name'],
        description=data.get('description', ''),
        parent_id=data.get('parent_id'),
        resume_data=data.get('resume_data', {}),
        skills=data.get('skills', {}),
        academic_metrics=data.get('academic_metrics', {}),
        target_roles=data.get('target_roles', []),
        companies=data.get('companies', []),
        learning_roadmap=data.get('learning_roadmap', []),
        interview_prep=data.get('interview_prep', {})
    )
    
    db.session.add(reality)
    db.session.commit()
    
    # Create initial snapshot
    snapshot = Snapshot(
        reality_id=reality.id,
        state_data={
            'resume_data': reality.resume_data,
            'skills': reality.skills,
            'academic_metrics': reality.academic_metrics,
            'target_roles': reality.target_roles,
            'companies': reality.companies,
            'learning_roadmap': reality.learning_roadmap,
            'interview_prep': reality.interview_prep
        },
        description='Initial state'
    )
    db.session.add(snapshot)
    db.session.commit()
    
    return jsonify({
        'message': 'Reality created',
        'reality': {
            'id': reality.id,
            'name': reality.name,
            'created_at': reality.created_at.isoformat()
        }
    }), 201

@app.route('/api/realities/<reality_id>', methods=['GET'])
@jwt_required()
def get_reality(reality_id):
    reality = Reality.query.get(reality_id)
    
    if not reality:
        return jsonify({'error': 'Reality not found'}), 404
    
    return jsonify({
        'id': reality.id,
        'name': reality.name,
        'description': reality.description,
        'parent_id': reality.parent_id,
        'is_active': reality.is_active,
        'resume_data': reality.resume_data,
        'skills': reality.skills,
        'academic_metrics': reality.academic_metrics,
        'target_roles': reality.target_roles,
        'companies': reality.companies,
        'learning_roadmap': reality.learning_roadmap,
        'interview_prep': reality.interview_prep,
        'created_at': reality.created_at.isoformat(),
        'last_modified': reality.last_modified.isoformat()
    }), 200

@app.route('/api/realities/<reality_id>', methods=['PUT'])
@jwt_required()
def update_reality(reality_id):
    reality = Reality.query.get(reality_id)
    
    if not reality:
        return jsonify({'error': 'Reality not found'}), 404
    
    data = request.get_json()
    
    # Create snapshot before update
    old_snapshot = Snapshot(
        reality_id=reality.id,
        state_data={
            'resume_data': reality.resume_data,
            'skills': reality.skills,
            'academic_metrics': reality.academic_metrics,
            'target_roles': reality.target_roles,
            'companies': reality.companies,
            'learning_roadmap': reality.learning_roadmap,
            'interview_prep': reality.interview_prep
        },
        description=f'Before update at {datetime.utcnow().isoformat()}'
    )
    db.session.add(old_snapshot)
    
    # Update fields
    reality.resume_data = data.get('resume_data', reality.resume_data)
    reality.skills = data.get('skills', reality.skills)
    reality.academic_metrics = data.get('academic_metrics', reality.academic_metrics)
    reality.target_roles = data.get('target_roles', reality.target_roles)
    reality.companies = data.get('companies', reality.companies)
    reality.learning_roadmap = data.get('learning_roadmap', reality.learning_roadmap)
    reality.interview_prep = data.get('interview_prep', reality.interview_prep)
    reality.last_modified = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({'message': 'Reality updated'}), 200

@app.route('/api/realities/<reality_id>/fork', methods=['POST'])
@jwt_required()
def fork_reality(reality_id):
    parent_reality = Reality.query.get(reality_id)
    
    if not parent_reality:
        return jsonify({'error': 'Parent reality not found'}), 404
    
    data = request.get_json()
    user_id = get_jwt_identity()
    
    new_reality = Reality(
        user_id=user_id,
        name=data.get('name', f"{parent_reality.name} (Fork)"),
        description=data.get('description', f"Forked from {parent_reality.name}"),
        parent_id=parent_reality.id,
        resume_data=json.loads(json.dumps(parent_reality.resume_data)) if parent_reality.resume_data else {},
        skills=json.loads(json.dumps(parent_reality.skills)) if parent_reality.skills else {},
        academic_metrics=json.loads(json.dumps(parent_reality.academic_metrics)) if parent_reality.academic_metrics else {},
        target_roles=json.loads(json.dumps(parent_reality.target_roles)) if parent_reality.target_roles else [],
        companies=json.loads(json.dumps(parent_reality.companies)) if parent_reality.companies else [],
        learning_roadmap=json.loads(json.dumps(parent_reality.learning_roadmap)) if parent_reality.learning_roadmap else [],
        interview_prep=json.loads(json.dumps(parent_reality.interview_prep)) if parent_reality.interview_prep else {}
    )
    
    db.session.add(new_reality)
    db.session.commit()
    
    return jsonify({
        'message': 'Reality forked',
        'new_reality': {
            'id': new_reality.id,
            'name': new_reality.name,
            'parent_id': new_reality.parent_id
        }
    }), 201

@app.route('/api/realities/<reality_id>/compare/<other_id>', methods=['GET'])
@jwt_required()
def compare_realities(reality_id, other_id):
    reality1 = Reality.query.get(reality_id)
    reality2 = Reality.query.get(other_id)
    
    if not reality1 or not reality2:
        return jsonify({'error': 'One or both realities not found'}), 404
    
    differences = {
        'skills_divergence': {
            'in_first_only': [],
            'in_second_only': [],
            'common': []
        },
        'target_roles': {
            'in_first_only': [],
            'in_second_only': [],
            'common': []
        },
        'companies': {
            'in_first_only': [],
            'in_second_only': [],
            'common': []
        },
        'learning_paths': {
            'in_first_only': [],
            'in_second_only': [],
            'common': []
        }
    }
    
    # Skills comparison
    skills1 = set(str(s) for s in (reality1.skills.get('technical', []) if reality1.skills else []))
    skills2 = set(str(s) for s in (reality2.skills.get('technical', []) if reality2.skills else []))
    
    differences['skills_divergence']['in_first_only'] = list(skills1 - skills2)
    differences['skills_divergence']['in_second_only'] = list(skills2 - skills1)
    differences['skills_divergence']['common'] = list(skills1 & skills2)
    
    # Target roles comparison
    roles1 = set(reality1.target_roles or [])
    roles2 = set(reality2.target_roles or [])
    
    differences['target_roles']['in_first_only'] = list(roles1 - roles2)
    differences['target_roles']['in_second_only'] = list(roles2 - roles1)
    differences['target_roles']['common'] = list(roles1 & roles2)
    
    return jsonify({
        'reality1': {'id': reality1.id, 'name': reality1.name},
        'reality2': {'id': reality2.id, 'name': reality2.name},
        'differences': differences
    }), 200

@app.route('/api/realities/<reality_id>/merge/<other_id>', methods=['POST'])
@jwt_required()
def merge_realities(reality_id, other_id):
    reality1 = Reality.query.get(reality_id)
    reality2 = Reality.query.get(other_id)
    
    if not reality1 or not reality2:
        return jsonify({'error': 'One or both realities not found'}), 404
    
    data = request.get_json()
    user_id = get_jwt_identity()
    
    # Merge strategy: intelligently combine fields
    merged_skills = {}
    if reality1.skills:
        merged_skills = json.loads(json.dumps(reality1.skills))
    if reality2.skills:
        for key, value in reality2.skills.items():
            if key in merged_skills:
                if isinstance(value, list):
                    merged_skills[key] = list(set(merged_skills[key] + value))
            else:
                merged_skills[key] = value
    
    merged_reality = Reality(
        user_id=user_id,
        name=data.get('name', f"Merged: {reality1.name} + {reality2.name}"),
        description=data.get('description', 'Merged reality combining multiple paths'),
        parent_id=reality1.id,
        resume_data=data.get('resume_data', reality1.resume_data),
        skills=merged_skills,
        academic_metrics=reality1.academic_metrics,
        target_roles=list(set((reality1.target_roles or []) + (reality2.target_roles or []))),
        companies=list(set((reality1.companies or []) + (reality2.companies or []))),
        learning_roadmap=data.get('learning_roadmap', reality1.learning_roadmap),
        interview_prep=data.get('interview_prep', reality1.interview_prep)
    )
    
    db.session.add(merged_reality)
    db.session.commit()
    
    return jsonify({
        'message': 'Realities merged',
        'merged_reality': {
            'id': merged_reality.id,
            'name': merged_reality.name
        }
    }), 201

# ===================== SNAPSHOT & ROLLBACK ENDPOINTS =====================

@app.route('/api/realities/<reality_id>/snapshots', methods=['GET'])
@jwt_required()
def get_snapshots(reality_id):
    snapshots = Snapshot.query.filter_by(reality_id=reality_id).order_by(Snapshot.created_at.desc()).all()
    
    return jsonify({
        'snapshots': [{
            'id': s.id,
            'created_at': s.created_at.isoformat(),
            'description': s.description
        } for s in snapshots]
    }), 200

@app.route('/api/realities/<reality_id>/rollback/<snapshot_id>', methods=['POST'])
@jwt_required()
def rollback_to_snapshot(reality_id, snapshot_id):
    reality = Reality.query.get(reality_id)
    snapshot = Snapshot.query.get(snapshot_id)
    
    if not reality or not snapshot:
        return jsonify({'error': 'Reality or snapshot not found'}), 404
    
    if snapshot.reality_id != reality_id:
        return jsonify({'error': 'Snapshot does not belong to this reality'}), 400
    
    # Create snapshot before rollback
    current_snapshot = Snapshot(
        reality_id=reality.id,
        state_data={
            'resume_data': reality.resume_data,
            'skills': reality.skills,
            'academic_metrics': reality.academic_metrics,
            'target_roles': reality.target_roles,
            'companies': reality.companies,
            'learning_roadmap': reality.learning_roadmap,
            'interview_prep': reality.interview_prep
        },
        description=f'Before rollback to {snapshot.created_at.isoformat()}'
    )
    db.session.add(current_snapshot)
    
    # Restore state
    state = snapshot.state_data
    reality.resume_data = state.get('resume_data', {})
    reality.skills = state.get('skills', {})
    reality.academic_metrics = state.get('academic_metrics', {})
    reality.target_roles = state.get('target_roles', [])
    reality.companies = state.get('companies', [])
    reality.learning_roadmap = state.get('learning_roadmap', [])
    reality.interview_prep = state.get('interview_prep', {})
    reality.last_modified = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({
        'message': 'Rolled back to snapshot',
        'rollback_point': snapshot.created_at.isoformat()
    }), 200

# ===================== AI COACHING ENDPOINTS =====================

@app.route('/api/coaching/analyze-path/<reality_id>', methods=['GET'])
@jwt_required()
def analyze_career_path(reality_id):
    reality = Reality.query.get(reality_id)
    
    if not reality:
        return jsonify({'error': 'Reality not found'}), 404
    
    # Use Groq for AI analysis
    prompt = f"""
    Analyze this career development plan and provide strategic guidance:
    
    Career Path: {reality.name}
    Description: {reality.description}
    Target Roles: {reality.target_roles}
    Target Companies: {reality.companies}
    Skills to Develop: {reality.skills}
    Learning Roadmap: {reality.learning_roadmap}
    
    Provide:
    1. Feasibility assessment (0-100%)
    2. Key strengths of this path
    3. Potential risks or gaps
    4. Prioritized next steps
    5. Timeline estimate (in months)
    
    Be concise and actionable.
    """
    
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "user", "content": prompt}
            ],
            max_tokens=1024,
            temperature=0.7
        )
        
        analysis = completion.choices[0].message.content
        
        return jsonify({
            'reality_id': reality_id,
            'analysis': analysis,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/coaching/interview-prep/<reality_id>', methods=['GET'])
@jwt_required()
def interview_preparation(reality_id):
    reality = Reality.query.get(reality_id)
    
    if not reality:
        return jsonify({'error': 'Reality not found'}), 404
    
    roles = ', '.join(reality.target_roles or [])
    companies = ', '.join(reality.companies or [])
    
    prompt = f"""
    Create a targeted interview preparation guide for this student:
    
    Target Roles: {roles}
    Target Companies: {companies}
    Current Skills: {reality.skills}
    
    Provide:
    1. Top 5 most likely interview questions (with answers)
    2. Technical preparation focus areas
    3. Behavioral preparation (with STAR examples)
    4. Company-specific prep strategies
    5. Weekly prep schedule (8 weeks)
    
    Be specific and actionable.
    """
    
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "user", "content": prompt}
            ],
            max_tokens=2048,
            temperature=0.7
        )
        
        prep_guide = completion.choices[0].message.content
        
        return jsonify({
            'reality_id': reality_id,
            'interview_guide': prep_guide,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/coaching/resolve-conflicts/<reality_id>', methods=['POST'])
@jwt_required()
def resolve_conflicts(reality_id):
    reality = Reality.query.get(reality_id)
    
    if not reality:
        return jsonify({'error': 'Reality not found'}), 404
    
    data = request.get_json()
    conflicts = data.get('conflicts', [])
    
    prompt = f"""
    A student has identified these conflicts in their career plan:
    
    {json.dumps(conflicts, indent=2)}
    
    Current Plan: {reality.name}
    Target Roles: {reality.target_roles}
    
    For each conflict, provide:
    1. Root cause analysis
    2. Resolution options (pros/cons)
    3. Recommended approach
    4. How to implement without losing progress
    
    Be practical and encouraging.
    """
    
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "user", "content": prompt}
            ],
            max_tokens=1024,
            temperature=0.7
        )
        
        resolution = completion.choices[0].message.content
        
        return jsonify({
            'reality_id': reality_id,
            'conflict_resolution': resolution
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ===================== ERROR HANDLERS =====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({'error': 'Server error'}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
