from datetime import datetime
from app import db

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    connected_accounts = db.relationship('ConnectedAccount', back_populates='user', lazy=True)
    files = db.relationship('File', back_populates='user', lazy=True)
    folders = db.relationship('Folder', back_populates='user', lazy=True)
    refresh_tokens = db.relationship('RefreshToken', back_populates='user', lazy=True)
