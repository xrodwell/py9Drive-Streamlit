from cryptography.fernet import Fernet
from config import Config

class FernetEncryption:
    def __init__(self, key: str = None):
        self.key = key or Config.TOKEN_ENCRYPTION_KEY
        self.fernet = Fernet(self.key.encode() if isinstance(self.key, str) else self.key)

    def encrypt(self, value: str) -> str:
        if not value:
            return None
        return self.fernet.encrypt(value.encode()).decode()

    def decrypt(self, encrypted_value: str) -> str:
        if not encrypted_value:
            return None
        return self.fernet.decrypt(encrypted_value.encode() if isinstance(encrypted_value, str) else encrypted_value).decode()

def encrypt(value: str, key: str) -> str:
    f = Fernet(key.encode() if isinstance(key, str) else key)
    return f.encrypt(value.encode()).decode()

def decrypt(value: str, key: str) -> str:
    f = Fernet(key.encode() if isinstance(key, str) else key)
    return f.decrypt(value.encode() if isinstance(value, str) else value).decode()
