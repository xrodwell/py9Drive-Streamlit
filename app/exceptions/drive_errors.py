from app.exceptions.app_error import AppError

class NoStorageAvailableError(AppError):
    def __init__(self, message: str = "No connected account has enough space"):
        super().__init__(message, 407)
