import secrets
from datetime import datetime, timedelta, timezone

from app.repositories.shared_link_repository import SharedLinkRepository
from app.repositories.file_repository import FileRepository
from app.services.drive_service import DriveService
from app.utils.hash_util import HashUtil


class SharingService:
    def __init__(self):
        self.shared_link_repo = SharedLinkRepository()
        self.file_repo = FileRepository()
        self.drive_service = DriveService()
        self.hash_util = HashUtil()

    def share(self, file_id: int, user_id: int) -> str:
        file = self.file_repo.find_by_id(file_id)
        if not file or file.user_id != user_id:
            raise ValueError("File not found")

        raw_token = secrets.token_urlsafe(32)

        self.shared_link_repo.create(file_id, raw_token, "share")
        return f"/files/preview/{raw_token}"

    def unshare(self, file_id: int, user_id: int) -> None:
        file = self.file_repo.find_by_id(file_id)
        if not file or file.user_id != user_id:
            raise ValueError("File not found")
        self.shared_link_repo.delete_by_file_and_type(file_id, "share")

    def generate_preview_token(self, file_id: int, user_id: int) -> str:
        file = self.file_repo.find_by_id(file_id)
        if not file or file.user_id != user_id:
            raise ValueError("File not found")

        raw_token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(hours=1)

        self.shared_link_repo.create(file_id, raw_token, "preview", expires_at)
        return f"/files/preview/{raw_token}"

    def get_file_from_share(self, token: str):

        link = self.shared_link_repo.find_by_hash(token)
        if not link:
            raise ValueError("Invalid or expired link")

        if link.expires_at and datetime.now(timezone.utc) > link.expires_at:
            raise ValueError("Link has expired")

        file = self.file_repo.find_by_id(link.file_id)
        if not file:
            raise ValueError("File not found")
        return file

    def list_shared_files(self, user_id: int) -> list:
        return self.shared_link_repo.find_all_shared_with_links(user_id)

    def is_share_valid(self, token: str) -> bool:
        try:
            self.get_file_from_share(token)
            return True
        except ValueError:
            return False
