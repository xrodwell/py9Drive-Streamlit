import bcrypt
from app import db
from app.repositories.user_repository import UserRepository
from app.repositories.token_repository import RefreshTokenRepository
from app.services.token_service import TokenService


class AuthService:
    def __init__(self, db_session=None, user_repo=None, token_service=None):
        from app import db
        self.db_session = db_session or db.session
        self.user_repo = user_repo or UserRepository(self.db_session)
        self.token_service = token_service or TokenService()
        self.refresh_token_repo = RefreshTokenRepository()

    def register(self, email, password):
        if self.user_repo.exists_by_email(email):
            raise ValueError("Email already registered")
        
        user = self.user_repo.create(email, password)
        return {"id": user.id, "email": user.email}

    def login(self, email, password):
        user = self.user_repo.find_by_email(email)
        
        if not user or not user.password_hash:
            raise ValueError("Invalid email or password")
            
        if not bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
            raise ValueError("Invalid email or password")

        access_token = self.token_service.generate_access_token({"user_id": user.id})
        refresh_token = self.token_service.generate_refresh_token(user.id)
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user": {"id": user.id, "email": user.email}
        }

    def refresh_token(self, refresh_token):
        token_data = self.token_service.verify_refresh_token(refresh_token)
        if not token_data:
            raise ValueError("Invalid or expired refresh token")
            
        new_access = self.token_service.generate_access_token({"user_id": token_data.user_id})
        return {"access_token": new_access}

    def logout(self, refresh_token):
        self.token_service.revoke_refresh_token(refresh_token)
