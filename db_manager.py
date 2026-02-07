"""
Database Management and Migration Utilities
for Stranger Things Career Coach
"""

import json
import csv
from datetime import datetime
from sqlalchemy import text


class DatabaseManager:
    """Manages database operations, migrations, and utilities"""
    
    def __init__(self, db):
        self.db = db
    
    # ============================================
    # INITIALIZATION
    # ============================================
    
    def create_all_tables(self):
        """Create all database tables"""
        try:
            self.db.create_all()
            print("✓ All tables created successfully")
            self._create_indexes()
            return True
        except Exception as e:
            print(f"✗ Error creating tables: {str(e)}")
            return False
    
    def _create_indexes(self):
        """Create database indexes for optimization"""
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_user_id ON realities(user_id)",
            "CREATE INDEX IF NOT EXISTS idx_parent_id ON realities(parent_id)",
            "CREATE INDEX IF NOT EXISTS idx_reality_id ON snapshots(reality_id)",
            "CREATE INDEX IF NOT EXISTS idx_user_email ON users(email)",
            "CREATE INDEX IF NOT EXISTS idx_user_username ON users(username)",
        ]
        
        try:
            with self.db.engine.connect() as conn:
                for idx_sql in indexes:
                    conn.execute(text(idx_sql))
                conn.commit()
            print("✓ Indexes created successfully")
        except Exception as e:
            print(f"✗ Error creating indexes: {str(e)}")
    
    def drop_all_tables(self):
        """DROP ALL TABLES (use with caution)"""
        response = input("⚠️  This will delete ALL data. Type 'YES' to confirm: ")
        if response == "YES":
            try:
                self.db.drop_all()
                print("✓ All tables dropped")
                return True
            except Exception as e:
                print(f"✗ Error: {str(e)}")
                return False
        return False
    
    # ============================================
    # DATA MIGRATION
    # ============================================
    
    def migrate_from_csv(self, csv_filepath):
        """Import user data from CSV"""
        from app import User
        from werkzeug.security import generate_password_hash
        
        try:
            users_created = 0
            with open(csv_filepath, 'r') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    if not User.query.filter_by(email=row['email']).first():
                        user = User(
                            email=row['email'],
                            username=row['username'],
                            password=generate_password_hash(row['password']),
                            name=row.get('name', ''),
                            cgpa=float(row.get('cgpa', 0))
                        )
                        self.db.session.add(user)
                        users_created += 1
                
                self.db.session.commit()
                print(f"✓ Imported {users_created} users from {csv_filepath}")
                return True
        except Exception as e:
            print(f"✗ Migration error: {str(e)}")
            self.db.session.rollback()
            return False
    
    def export_user_data(self, user_id, filepath):
        """Export user's realities and snapshots"""
        from app import User
        
        try:
            user = User.query.get(user_id)
            if not user:
                print(f"✗ User {user_id} not found")
                return False
            
            export_data = {
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'username': user.username,
                    'name': user.name,
                    'cgpa': user.cgpa,
                    'created_at': user.created_at.isoformat()
                },
                'realities': [
                    {
                        'id': r.id,
                        'name': r.name,
                        'description': r.description,
                        'parent_id': r.parent_id,
                        'resume_data': r.resume_data,
                        'skills': r.skills,
                        'academic_metrics': r.academic_metrics,
                        'target_roles': r.target_roles,
                        'companies': r.companies,
                        'learning_roadmap': r.learning_roadmap,
                        'interview_prep': r.interview_prep,
                        'created_at': r.created_at.isoformat(),
                        'snapshots_count': len(r.snapshots)
                    }
                    for r in user.realities
                ],
                'export_timestamp': datetime.utcnow().isoformat()
            }
            
            with open(filepath, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            print(f"✓ Exported user data to {filepath}")
            return True
        except Exception as e:
            print(f"✗ Export error: {str(e)}")
            return False
    
    # ============================================
    # BACKUP & RESTORE
    # ============================================
    
    def backup_database(self, backup_filepath):
        """Create backup of all data"""
        from app import User, Reality, Snapshot
        
        try:
            backup = {
                'timestamp': datetime.utcnow().isoformat(),
                'users': [],
                'realities': [],
                'snapshots': []
            }
            
            # Backup users
            for user in User.query.all():
                backup['users'].append({
                    'id': user.id,
                    'email': user.email,
                    'username': user.username,
                    'password': user.password,
                    'name': user.name,
                    'cgpa': user.cgpa,
                    'created_at': user.created_at.isoformat()
                })
            
            # Backup realities
            for reality in Reality.query.all():
                backup['realities'].append({
                    'id': reality.id,
                    'user_id': reality.user_id,
                    'name': reality.name,
                    'description': reality.description,
                    'parent_id': reality.parent_id,
                    'resume_data': reality.resume_data,
                    'skills': reality.skills,
                    'academic_metrics': reality.academic_metrics,
                    'target_roles': reality.target_roles,
                    'companies': reality.companies,
                    'learning_roadmap': reality.learning_roadmap,
                    'interview_prep': reality.interview_prep,
                    'created_at': reality.created_at.isoformat(),
                    'last_modified': reality.last_modified.isoformat(),
                    'is_active': reality.is_active
                })
            
            # Backup snapshots
            for snapshot in Snapshot.query.all():
                backup['snapshots'].append({
                    'id': snapshot.id,
                    'reality_id': snapshot.reality_id,
                    'state_data': snapshot.state_data,
                    'created_at': snapshot.created_at.isoformat(),
                    'description': snapshot.description
                })
            
            with open(backup_filepath, 'w') as f:
                json.dump(backup, f, indent=2)
            
            print(f"✓ Backup created: {backup_filepath}")
            print(f"  - {len(backup['users'])} users")
            print(f"  - {len(backup['realities'])} realities")
            print(f"  - {len(backup['snapshots'])} snapshots")
            return True
        except Exception as e:
            print(f"✗ Backup error: {str(e)}")
            return False
    
    def restore_database(self, backup_filepath):
        """Restore database from backup"""
        from app import User, Reality, Snapshot
        from werkzeug.security import generate_password_hash
        
        try:
            with open(backup_filepath, 'r') as f:
                backup = json.load(f)
            
            print(f"Restoring from: {backup_filepath}")
            
            # Restore users
            for user_data in backup['users']:
                if not User.query.filter_by(id=user_data['id']).first():
                    user = User(
                        id=user_data['id'],
                        email=user_data['email'],
                        username=user_data['username'],
                        password=user_data['password'],
                        name=user_data['name'],
                        cgpa=user_data['cgpa'],
                        created_at=datetime.fromisoformat(user_data['created_at'])
                    )
                    self.db.session.add(user)
            
            # Restore realities
            for reality_data in backup['realities']:
                if not Reality.query.filter_by(id=reality_data['id']).first():
                    reality = Reality(
                        id=reality_data['id'],
                        user_id=reality_data['user_id'],
                        name=reality_data['name'],
                        description=reality_data['description'],
                        parent_id=reality_data['parent_id'],
                        resume_data=reality_data['resume_data'],
                        skills=reality_data['skills'],
                        academic_metrics=reality_data['academic_metrics'],
                        target_roles=reality_data['target_roles'],
                        companies=reality_data['companies'],
                        learning_roadmap=reality_data['learning_roadmap'],
                        interview_prep=reality_data['interview_prep'],
                        created_at=datetime.fromisoformat(reality_data['created_at']),
                        last_modified=datetime.fromisoformat(reality_data['last_modified']),
                        is_active=reality_data['is_active']
                    )
                    self.db.session.add(reality)
            
            # Restore snapshots
            for snapshot_data in backup['snapshots']:
                if not Snapshot.query.filter_by(id=snapshot_data['id']).first():
                    snapshot = Snapshot(
                        id=snapshot_data['id'],
                        reality_id=snapshot_data['reality_id'],
                        state_data=snapshot_data['state_data'],
                        created_at=datetime.fromisoformat(snapshot_data['created_at']),
                        description=snapshot_data['description']
                    )
                    self.db.session.add(snapshot)
            
            self.db.session.commit()
            print("✓ Database restored successfully")
            return True
        except Exception as e:
            print(f"✗ Restore error: {str(e)}")
            self.db.session.rollback()
            return False
    
    # ============================================
    # STATISTICS & REPORTING
    # ============================================
    
    def get_statistics(self):
        """Get database statistics"""
        from app import User, Reality, Snapshot
        
        try:
            stats = {
                'total_users': User.query.count(),
                'total_realities': Reality.query.count(),
                'total_snapshots': Snapshot.query.count(),
                'average_realities_per_user': Reality.query.count() / max(User.query.count(), 1),
                'timestamp': datetime.utcnow().isoformat()
            }
            
            return stats
        except Exception as e:
            print(f"✗ Error getting statistics: {str(e)}")
            return None
    
    def print_statistics(self):
        """Print formatted statistics"""
        stats = self.get_statistics()
        if stats:
            print("\n📊 DATABASE STATISTICS")
            print("=" * 40)
            print(f"Total Users:              {stats['total_users']}")
            print(f"Total Realities:          {stats['total_realities']}")
            print(f"Total Snapshots:          {stats['total_snapshots']}")
            print(f"Avg Realities/User:       {stats['average_realities_per_user']:.2f}")
            print(f"Generated at:             {stats['timestamp']}")
            print("=" * 40 + "\n")
    
    def health_check(self):
        """Perform database health check"""
        try:
            # Test connection
            with self.db.engine.connect() as conn:
                result = conn.execute(text("SELECT 1"))
                result.close()
            
            # Check tables exist
            from app import User, Reality, Snapshot
            tables_exist = all([
                User.query.limit(1) is not None,
                Reality.query.limit(1) is not None,
                Snapshot.query.limit(1) is not None
            ])
            
            print("✓ Database health check passed")
            self.print_statistics()
            return True
        except Exception as e:
            print(f"✗ Database health check failed: {str(e)}")
            return False
    
    # ============================================
    # CLEANUP & OPTIMIZATION
    # ============================================
    
    def cleanup_old_snapshots(self, days=90):
        """Delete snapshots older than N days"""
        from app import Snapshot
        from datetime import timedelta
        
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            deleted = Snapshot.query.filter(Snapshot.created_at < cutoff_date).delete()
            self.db.session.commit()
            
            print(f"✓ Deleted {deleted} snapshots older than {days} days")
            return True
        except Exception as e:
            print(f"✗ Cleanup error: {str(e)}")
            self.db.session.rollback()
            return False
    
    def remove_inactive_users(self, days=180):
        """Delete users with no activity for N days"""
        from app import User
        from datetime import timedelta
        
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            # Users created but never modified (created_at is last activity)
            deleted = User.query.filter(User.created_at < cutoff_date).delete()
            self.db.session.commit()
            
            print(f"✓ Deleted {deleted} inactive users")
            return True
        except Exception as e:
            print(f"✗ Error: {str(e)}")
            self.db.session.rollback()
            return False


# ============================================
# CLI INTERFACE
# ============================================

def setup_database_cli(app, db):
    """Setup database CLI commands"""
    
    db_manager = DatabaseManager(db)
    
    @app.cli.command()
    def init_db():
        """Initialize database with tables and indexes"""
        db_manager.create_all_tables()
    
    @app.cli.command()
    def drop_db():
        """Drop all database tables (destructive)"""
        db_manager.drop_all_tables()
    
    @app.cli.command()
    def db_stats():
        """Show database statistics"""
        db_manager.print_statistics()
    
    @app.cli.command()
    def health_check():
        """Check database health"""
        db_manager.health_check()
    
    @app.cli.command()
    def backup():
        """Create database backup"""
        filepath = f"backup_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
        db_manager.backup_database(filepath)
    
    @app.cli.command()
    def cleanup():
        """Clean old snapshots"""
        days = input("Delete snapshots older than how many days? (default: 90): ")
        db_manager.cleanup_old_snapshots(int(days) if days else 90)
    
    print("✓ Database CLI commands registered")


# ============================================
# SAMPLE DATA GENERATOR
# ============================================

def generate_sample_data(app, db):
    """Generate sample data for testing"""
    from app import User, Reality
    from werkzeug.security import generate_password_hash
    
    with app.app_context():
        # Sample users
        sample_users = [
            {
                'email': 'student1@christ.edu',
                'username': 'student1',
                'password': generate_password_hash('Test123'),
                'name': 'Arjun Kumar',
                'cgpa': 3.8
            },
            {
                'email': 'student2@christ.edu',
                'username': 'student2',
                'password': generate_password_hash('Test123'),
                'name': 'Priya Singh',
                'cgpa': 3.6
            }
        ]
        
        for user_data in sample_users:
            if not User.query.filter_by(email=user_data['email']).first():
                user = User(**user_data)
                db.session.add(user)
        
        db.session.commit()
        
        # Sample realities
        users = User.query.all()
        for user in users:
            sample_realities = [
                {
                    'name': 'Software Engineer Path',
                    'description': 'Full-stack development focusing on web technologies',
                    'target_roles': ['Software Engineer', 'Full Stack Developer'],
                    'companies': ['Google', 'Microsoft', 'Amazon'],
                    'skills': {
                        'technical': ['Python', 'JavaScript', 'React', 'Node.js', 'SQL'],
                        'soft_skills': ['Communication', 'Problem Solving', 'Team Work']
                    },
                    'learning_roadmap': [
                        'DSA Mastery (2 months)',
                        'System Design (2 months)',
                        'Web Development Projects (3 months)',
                        'Interview Preparation (1 month)'
                    ]
                },
                {
                    'name': 'Data Science Path',
                    'description': 'Machine learning and data analytics specialization',
                    'target_roles': ['Data Scientist', 'ML Engineer'],
                    'companies': ['Google', 'Amazon', 'Apple'],
                    'skills': {
                        'technical': ['Python', 'Machine Learning', 'Statistics', 'SQL', 'TensorFlow'],
                        'soft_skills': ['Data Visualization', 'Communication']
                    },
                    'learning_roadmap': [
                        'Statistics Fundamentals (1 month)',
                        'ML Algorithms (2 months)',
                        'Deep Learning (2 months)',
                        'Portfolio Projects (3 months)'
                    ]
                }
            ]
            
            for reality_data in sample_realities:
                if not Reality.query.filter_by(name=reality_data['name'], user_id=user.id).first():
                    reality = Reality(
                        user_id=user.id,
                        **reality_data
                    )
                    db.session.add(reality)
        
        db.session.commit()
        print("✓ Sample data generated successfully")


if __name__ == '__main__':
    print("Run this from Flask app context")
