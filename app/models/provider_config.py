from app import db

class ProviderConfig(db.Model):
    __tablename__ = 'provider_configs'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    client_id = db.Column(db.Text, nullable=False)
    client_secret = db.Column(db.Text, nullable=False)
    redirect_uri = db.Column(db.Text, nullable=False)
