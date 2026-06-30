from datetime import datetime
from app import db

class File(db.Model):
    __tablename__ = 'files'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    account_id = db.Column(db.Integer, db.ForeignKey('connected_accounts.id'), nullable=False)
    folder_id = db.Column(db.Integer, db.ForeignKey('folders.id'), nullable=True)
    google_file_id = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(255), nullable=False)
    mime_type = db.Column(db.String(255), nullable=False)
    size_bytes = db.Column(db.BigInteger, nullable=False)
    share_token_hash = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_folder = db.Column(db.Boolean, default=False, nullable=False)

    user = db.relationship('User', back_populates='files')
    account = db.relationship('ConnectedAccount', back_populates='files')
    folder = db.relationship('Folder', back_populates='files')
    shared_links = db.relationship('SharedLink', back_populates='file', cascade='all, delete-orphan')
