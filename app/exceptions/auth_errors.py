from app.exceptions.app_error import AppError

class AuthError(AppError):
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, 401)

class TokenExpiredError(AuthError):
    def __init__(self):
        super().__init__("Token has expired")
