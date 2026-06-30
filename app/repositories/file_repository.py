from typing import List, Optional
from app import db
from app.models.file import File

class FileRepository:
    def find_by_user(self, user_id: int) -> List[File]:
        return File.query.filter_by(user_id=user_id).all()

    def find_by_folder(self, user_id: int, folder_id: Optional[int]) -> List[File]:
        return File.query.filter_by(user_id=user_id, folder_id=folder_id).all()

    def find_by_id(self, file_id: int) -> Optional[File]:
        return File.query.get(file_id)

    def find_by_google_id(self, google_file_id: str) -> Optional[File]:
        return File.query.filter_by(google_file_id=google_file_id).first()

    def search(self, user_id: int, query: str) -> List[File]:
        return File.query.filter(File.user_id == user_id, File.name.ilike(f"%{query}%")).all()

    def create(self, data: dict) -> File:
        file = File(**data)
        db.session.add(file)
        db.session.commit()
        return file

    def update(self, file_id: int, data: dict) -> Optional[File]:
        file = self.find_by_id(file_id)
        if file:
            for key, value in data.items():
                setattr(file, key, value)
            db.session.commit()
        return file

    def delete(self, file_id: int) -> None:
        file = self.find_by_id(file_id)
        if file:
            db.session.delete(file)
            db.session.commit()
