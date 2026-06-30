import datetime
from app.utils.jwt_handler import create_token, decode_token
from app.utils.encryption import FernetEncryption
from app.utils.hash_util import HashUtil
from config import Config


class TokenService:
    def __init__(self, db_session=None):
        from app import db
        from app.repositories.token_repository import RefreshTokenRepository
        self.db_session = db_session or db.session
        self.encryption = FernetEncryption()
        self.hash_util = HashUtil()
        self.refresh_token_repo = RefreshTokenRepository()

    def generate_access_token(self, payload: dict) -> str:
        return create_token(payload, Config.JWT_ACCESS_SECRET, Config.JWT_ACCESS_TTL_SECONDS)

    def generate_refresh_token(self, user_id: int) -> str:
        import secrets
        raw_token = secrets.token_hex(32)
        token_hash = self.hash_util.hash_sha256(raw_token)
        
        expires_at = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=Config.JWT_REFRESH_TTL_DAYS)
        self.refresh_token_repo.create(user_id, token_hash, expires_at)
        
        return raw_token

    def verify_refresh_token(self, raw_token: str):
        token_hash = self.hash_util.hash_sha256(raw_token)
        token_record = self.refresh_token_repo.find_by_hash(token_hash)
        
        if not token_record:
            return None
            
        if token_record.expires_at and datetime.datetime.now(datetime.timezone.utc) > token_record.expires_at:
            return None
            
        return token_record

    def revoke_refresh_token(self, raw_token: str) -> None:
        token_hash = self.hash_util.hash_sha256(raw_token)
        self.refresh_token_repo.delete_by_hash(token_hash)

    def encrypt_value(self, value: str) -> str:
        return self.encryption.encrypt(value)

    def decrypt_value(self, encrypted_value: str) -> str:
        return self.encryption.decrypt(encrypted_value)
