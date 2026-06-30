from flask import Blueprint, jsonify, g
from app.services.storage_service import StorageService
from app.utils.auth_middleware import require_auth

storage_bp = Blueprint("storage", __name__, url_prefix="/storage")
storage_service = StorageService()


@storage_bp.route("/summary", methods=["GET"])
@require_auth
def storage_summary():
    user = g.current_user
    summary = storage_service.get_quota_summary(user.id)
    return jsonify(summary), 200
