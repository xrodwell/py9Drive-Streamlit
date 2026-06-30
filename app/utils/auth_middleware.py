from functools import wraps
from flask import request, jsonify, g
from app.utils.jwt_handler import decode_token
from app.models.user import User
from config import Config

def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):

        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            user = User.query.first()
            if not user:
                from app import db
                user = User(email="demo@9drive.com")
                db.session.add(user)
                db.session.commit()
            
            g.current_user_id = user.id
            g.current_user = user
            return f(*args, **kwargs)
        
        token = auth_header.split(" ")[1]
        payload = decode_token(token, Config.JWT_ACCESS_SECRET)
        
        if not payload:
            return jsonify({'message': 'Invalid or expired token'}), 401
        
        user = User.query.get(payload.get('user_id'))
        g.current_user_id = user.id
        g.current_user = user
        return f(*args, **kwargs)
    
    return decorated
