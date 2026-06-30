from app import db
from app.models.file import File
from app.models.shared_link import SharedLink


class SharedLinkRepository:
    def create(self, file_id: int, token_hash: str, link_type: str, expires_at=None) -> SharedLink:
        link = SharedLink(
            file_id=file_id,
            token_hash=token_hash,
            type=link_type,
            expires_at=expires_at,
        )
        db.session.add(link)
        db.session.commit()
        return link

    def find_by_hash(self, token_hash: str) -> SharedLink | None:
        return SharedLink.query.filter_by(token_hash=token_hash).first()

    def find_by_file(self, file_id: int) -> list[SharedLink]:
        return SharedLink.query.filter_by(file_id=file_id).all()

    def find_all_shared_with_links(self, user_id: int):
        return (
            db.session.query(File, SharedLink)
            .join(SharedLink, File.id == SharedLink.file_id)
            .filter(File.user_id == user_id)
            .all()
        )

    def delete_by_file_and_type(self, file_id: int, link_type: str = None) -> None:
        query = SharedLink.query.filter_by(file_id=file_id)
        if link_type:
            query = query.filter_by(type=link_type)
        links = query.all()
        for link in links:
            db.session.delete(link)
        db.session.commit()

    def delete_expired(self) -> None:
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc)
        expired = SharedLink.query.filter(
            SharedLink.expires_at.isnot(None),
            SharedLink.expires_at < now
        ).all()
        for link in expired:
            db.session.delete(link)
        db.session.commit()