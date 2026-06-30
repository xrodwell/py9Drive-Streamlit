from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.connected_account import ConnectedAccount

class ConnectedAccountRepository:
    def __init__(self, session: Session):
        self.session = session

    def find_by_user(self, user_id: int) -> List[ConnectedAccount]:
        return self.session.query(ConnectedAccount).filter_by(user_id=user_id).all()

    def find_by_id(self, account_id: int) -> Optional[ConnectedAccount]:
        return self.session.query(ConnectedAccount).filter_by(id=account_id).first()

    def create(self, data: dict) -> ConnectedAccount:
        account = ConnectedAccount(**data)
        self.session.add(account)
        self.session.commit()
        self.session.refresh(account)
        return account

    def update_quota(self, account_id: int, used: int, total: int) -> Optional[ConnectedAccount]:
        from datetime import datetime
        account = self.find_by_id(account_id)
        if account:
            account.quota_used_bytes = used
            account.quota_total_bytes = total
            account.last_synced_at = datetime.utcnow()
            self.session.commit()
        return account

    def update_tokens(self, account_id: int, access: str, refresh: str) -> Optional[ConnectedAccount]:
        account = self.find_by_id(account_id)
        if account:
            account.access_token = access
            account.refresh_token = refresh
            self.session.commit()
        return account

    def delete(self, account_id: int) -> None:
        account = self.find_by_id(account_id)
        if account:
            self.session.delete(account)
            self.session.commit()
