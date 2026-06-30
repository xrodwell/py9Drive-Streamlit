from app.exceptions.app_error import AppError

class FileError(AppError):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message, status_code)

class FileNotFoundError(FileError):
    def __init__(self):
        super().__init__("File not found", 404)
