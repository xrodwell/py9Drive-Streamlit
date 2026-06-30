from app.repositories.file_repository import FileRepository
from app.repositories.folder_repository import FolderRepository
from app.services.drive_service import DriveService


class FileService:
    def __init__(self, db_session=None):
        from app import db
        self.db_session = db_session or db.session
        self.file_repo = FileRepository()
        self.folder_repo = FolderRepository()
        self.drive_service = DriveService(self.db_session)

    def list_files(self, user_id: int, folder_id: int = None) -> list:
        if folder_id:
            return self.file_repo.find_by_folder(user_id, folder_id)
        return self.file_repo.find_by_user(user_id)

    def get_file(self, file_id: int, user_id: int):
        file = self.file_repo.find_by_id(file_id)
        if not file or file.user_id != user_id:
            raise ValueError("File not found")
        return file

    def rename(self, file_id: int, new_name: str, user_id: int):
        file = self.get_file(file_id, user_id)
        return self.file_repo.update(file_id, {"name": new_name})

    def move(self, file_id: int, target_folder_id: int, user_id: int):
        file = self.get_file(file_id, user_id)

        if target_folder_id:
            folder = self.folder_repo.find_by_id(target_folder_id)
            if not folder:
                raise ValueError("Target folder not found")

        return self.file_repo.update(file_id, {"folder_id": target_folder_id})

    def delete(self, file_id: int, user_id: int) -> None:
        file = self.get_file(file_id, user_id)
        try:
            self.drive_service.delete_from_drive(file.google_file_id, file.account_id)
        except Exception:
            pass
        self.file_repo.delete(file_id)

    def get_view_url(self, file_id: int, user_id: int) -> str:
        file = self.get_file(file_id, user_id)
        return self.drive_service.get_download_url(file.id)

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
