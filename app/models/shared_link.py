from datetime import datetime
from app import db

class SharedLink(db.Model):
    __tablename__ = 'shared_links'

    id = db.Column(db.Integer, primary_key=True)
    file_id = db.Column(db.Integer, db.ForeignKey('files.id'), nullable=False)
    token_hash = db.Column(db.String(255), nullable=False)
    type = db.Column(db.Enum('share', 'preview', name='shared_link_type'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    expires_at = db.Column(db.DateTime, nullable=True)

    file = db.relationship('File', back_populates='shared_links', lazy=True)
