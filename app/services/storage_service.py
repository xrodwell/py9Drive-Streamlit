from app.repositories.account_repository import ConnectedAccountRepository
from app.services.drive_service import DriveService


class StorageService:
    def __init__(self, db_session=None):
        from app import db
        self.db_session = db_session or db.session
        self.account_repo = ConnectedAccountRepository(self.db_session)
        self.drive_service = DriveService(self.db_session)

    def get_quota_summary(self, user_id: int) -> dict:
        accounts = self.account_repo.find_by_user(user_id)
        total_used = sum(a.quota_used_bytes for a in accounts if a.quota_used_bytes)
        total_quota = sum(a.quota_total_bytes for a in accounts if a.quota_total_bytes)
        remaining = total_quota - total_used

        accounts_detail = []
        for acc in accounts:
            accounts_detail.append({
                "id": acc.id,
                "google_email": acc.google_email,
                "used_bytes": acc.quota_used_bytes or 0,
                "total_bytes": acc.quota_total_bytes or 0,
            })

        return {
            "total_used_bytes": total_used,
            "total_quota_bytes": total_quota,
            "remaining_bytes": remaining,
            "total_accounts": len(accounts),
            "accounts": accounts_detail,
        }

    def route_upload(self, user_id: int, file_size: int):
        return self.drive_service.pick_account(user_id, file_size)
