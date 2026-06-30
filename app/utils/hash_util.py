import hashlib

class HashUtil:
    @staticmethod
    def hash_sha256(value: str) -> str:
        return hashlib.sha256(value.encode()).hexdigest()

    @staticmethod
    def verify_hash(value: str, hash_value: str) -> bool:
        return HashUtil.hash_sha256(value) == hash_value

def hash_sha256(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()

def verify_hash(value: str, hash_value: str) -> bool:
    return hash_sha256(value) == hash_value
