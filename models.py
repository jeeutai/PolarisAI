from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from app import db

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    school = db.Column(db.String(100))
    grade = db.Column(db.String(20))
    student_id = db.Column(db.String(50))
    is_admin = db.Column(db.Boolean, default=False)
    active = db.Column(db.Boolean, default=True)  # Renamed to avoid conflict with UserMixin
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    def __init__(self, username=None, email=None, password_hash=None, full_name=None, 
                 school=None, grade=None, student_id=None, is_admin=False):
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.full_name = full_name
        self.school = school
        self.grade = grade
        self.student_id = student_id
        self.is_admin = is_admin
        self.active = True
        
    @property
    def is_active(self) -> bool:
        return bool(self.active)
        
    @is_active.setter  
    def is_active(self, value: bool):
        self.active = value
    
    # Relationships
    chat_sessions = db.relationship('ChatSession', backref='user', lazy=True)
    activity_logs = db.relationship('ActivityLog', backref='user', lazy=True)
    notes = db.relationship('Note', backref='user', lazy=True, cascade='all, delete-orphan')

class ChatSession(db.Model):
    __tablename__ = 'chat_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False, default='새 대화')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __init__(self, user_id=None, title='새 대화'):
        self.user_id = user_id
        self.title = title
    
    # Relationships
    messages = db.relationship('ChatMessage', backref='session', lazy=True, cascade='all, delete-orphan')

class ChatMessage(db.Model):
    __tablename__ = 'chat_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('chat_sessions.id'), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # user, assistant, system
    content = db.Column(db.Text, nullable=False)
    model_used = db.Column(db.String(50))
    reliability_score = db.Column(db.Float)
    plagiarism_score = db.Column(db.Float)
    processing_time = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __init__(self, session_id=None, role=None, content=None, model_used=None, 
                 reliability_score=None, plagiarism_score=None, processing_time=None):
        self.session_id = session_id
        self.role = role
        self.content = content
        self.model_used = model_used
        self.reliability_score = reliability_score
        self.plagiarism_score = plagiarism_score
        self.processing_time = processing_time

class ActivityLog(db.Model):
    __tablename__ = 'activity_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    action = db.Column(db.String(100), nullable=False)
    details = db.Column(db.Text)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(500))
    session_id = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __init__(self, user_id=None, action=None, details=None, ip_address=None, 
                 user_agent=None, session_id=None):
        self.user_id = user_id
        self.action = action
        self.details = details
        self.ip_address = ip_address
        self.user_agent = user_agent
        self.session_id = session_id

class Document(db.Model):
    __tablename__ = 'documents'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text)
    file_type = db.Column(db.String(20))  # html, pdf, txt, csv
    file_path = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __init__(self, user_id=None, title=None, content=None, file_type=None, file_path=None):
        self.user_id = user_id
        self.title = title
        self.content = content
        self.file_type = file_type
        self.file_path = file_path

class ResearchData(db.Model):
    __tablename__ = 'research_data'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    query = db.Column(db.String(500), nullable=False)
    url = db.Column(db.String(1000))
    title = db.Column(db.String(300))
    content = db.Column(db.Text)
    summary = db.Column(db.Text)
    source_reliability = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __init__(self, user_id=None, query="", url=None, title=None, content=None, 
                 summary=None, source_reliability=None):
        self.user_id = user_id
        self.query = query or ""
        self.url = url
        self.title = title
        self.content = content
        self.summary = summary
        self.source_reliability = source_reliability

class Note(db.Model):
    __tablename__ = 'notes'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    tags = db.Column(db.String(500))  # JSON string of tags
    category = db.Column(db.String(50))
    is_favorite = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __init__(self, user_id=None, title=None, content=None, tags=None, category=None):
        self.user_id = user_id
        self.title = title
        self.content = content
        self.tags = tags
        self.category = category
        self.is_favorite = False
    
    def to_dict(self):
        import json
        tags_list = []
        if self.tags:
            try:
                tags_list = json.loads(self.tags)
            except:
                tags_list = []
        
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'tags': tags_list,
            'category': self.category,
            'is_favorite': self.is_favorite,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
