from typing import List, Optional
from app import db
from app.models.folder import Folder

class FolderRepository:
    def find_by_user(self, user_id: int) -> List[Folder]:
        return Folder.query.filter_by(user_id=user_id).all()

    def find_by_id(self, folder_id: int) -> Optional[Folder]:
        return Folder.query.get(folder_id)

    def find_recent(self, user_id: int, limit: int) -> List[Folder]:
        return Folder.query.filter_by(user_id=user_id).order_by(Folder.created_at.desc()).limit(limit).all()

    def create(self, user_id: int, name: str) -> Folder:
        folder = Folder(user_id=user_id, name=name)
        db.session.add(folder)
        db.session.commit()
        return folder

    def delete(self, folder_id: int) -> None:
        folder = self.find_by_id(folder_id)
        if folder:
            db.session.delete(folder)
            db.session.commit()
