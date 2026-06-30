from app import db
from app.models.refresh_token import RefreshToken


class RefreshTokenRepository:
    def create(self, user_id: int, token_hash: str, expires_at) -> RefreshToken:
        token = RefreshToken(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        db.session.add(token)
        db.session.commit()
        return token

    def find_by_hash(self, token_hash: str) -> RefreshToken | None:
        return RefreshToken.query.filter_by(token_hash=token_hash).first()

    def delete_by_hash(self, token_hash: str) -> None:
        token = RefreshToken.query.filter_by(token_hash=token_hash).first()
        if token:
            db.session.delete(token)
            db.session.commit()

    def delete_expired(self) -> None:
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc)
        expired = RefreshToken.query.filter(RefreshToken.expires_at < now).all()
        for token in expired:
            db.session.delete(token)
        db.session.commit()
