from app import db
from app.repositories.file_repository import FileRepository
from app.services.drive_service import DriveService


class BatchService:
    def __init__(self):
        self.file_repo = FileRepository()
        self.drive_service = DriveService()

    def batch_update(self, file_ids: list[int], user_id: int, updates: dict) -> int:
        updated = 0
        for fid in file_ids:
            file = self.file_repo.find_by_id(fid)
            if file and file.user_id == user_id:
                self.file_repo.update(fid, updates)
                updated += 1
        return updated

    def batch_delete(self, file_ids: list[int], user_id: int) -> int:
        deleted = 0
        for fid in file_ids:
            file = self.file_repo.find_by_id(fid)
            if file and file.user_id == user_id:
                try:
                    self.drive_service.delete_from_drive(file.google_file_id, file.account_id)
                    self.file_repo.delete(fid)
                    deleted += 1
                except Exception:
                    continue
        return deleted
