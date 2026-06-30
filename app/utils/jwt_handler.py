import jwt
import datetime
from typing import Dict

def create_token(payload: dict, secret: str, ttl_seconds: int) -> str:
    payload_copy = payload.copy()
    payload_copy['exp'] = datetime.datetime.utcnow() + datetime.timedelta(seconds=ttl_seconds)
    payload_copy['iat'] = datetime.datetime.utcnow()
    return jwt.encode(payload_copy, secret, algorithm="HS256")

def decode_token(token: str, secret: str) -> dict:
    try:
        return jwt.decode(token, secret, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None
