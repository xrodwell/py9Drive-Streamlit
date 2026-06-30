from app.repositories.folder_repository import FolderRepository


class FolderService:
    def __init__(self):
        self.folder_repo = FolderRepository()

    def list_folders(self, user_id: int) -> list:
        return self.folder_repo.find_by_user(user_id)

    def get_recent(self, user_id: int, limit: int = 5) -> list:
        return self.folder_repo.find_recent(user_id, limit)

    def create(self, name: str, user_id: int):
        if not name or not name.strip():
            raise ValueError("Folder name cannot be empty")
        return self.folder_repo.create(user_id, name.strip())

    def delete(self, folder_id: int, user_id: int) -> None:
        folder = self.folder_repo.find_by_id(folder_id)
        if not folder or folder.user_id != user_id:
            raise ValueError("Folder not found")
        self.folder_repo.delete(folder_id)
