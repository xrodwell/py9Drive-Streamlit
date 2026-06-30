from sqlalchemy import Column, Integer, String, Text, BigInteger, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app import db

class ConnectedAccount(db.Model):
    __tablename__ = 'connected_accounts'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    google_email = Column(String(255), nullable=False)

    access_token = Column(Text, nullable=False)

    refresh_token = Column(Text, nullable=False)
    quota_total_bytes = Column(BigInteger, nullable=False)
    quota_used_bytes = Column(BigInteger, nullable=False)
    last_synced_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="connected_accounts")
    files = relationship("File", back_populates="account")

    def __repr__(self):
        return f"<ConnectedAccount {self.google_email}>"
