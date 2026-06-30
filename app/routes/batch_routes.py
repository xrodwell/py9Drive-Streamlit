from flask import Blueprint, request, jsonify, g
from app.services.file_service import FileService
from app.utils.auth_middleware import require_auth

batch_bp = Blueprint("batch", __name__, url_prefix="/files/batch")
file_service = FileService()


@batch_bp.route("/update", methods=["PATCH"])
@require_auth
def batch_update_files():
    user = g.current_user
    data = request.get_json() or {}
    file_ids = data.get("file_ids")
    updates = data.get("updates")

    if not file_ids or not isinstance(file_ids, list):
        return jsonify({"error": "file_ids list is required"}), 400
    if not updates or not isinstance(updates, dict):
        return jsonify({"error": "updates dictionary is required"}), 400

    updated_count = file_service.batch_update(file_ids, user.id, updates)
    return jsonify({"message": f"{updated_count} files updated"}), 200


@batch_bp.route("/delete", methods=["DELETE"])
@require_auth
def batch_delete_files():
    user = g.current_user
    data = request.get_json() or {}
    file_ids = data.get("file_ids")

    if not file_ids or not isinstance(file_ids, list):
        return jsonify({"error": "file_ids list is required"}), 400

    deleted_count = file_service.batch_delete(file_ids, user.id)
    return jsonify({"message": f"{deleted_count} files deleted"}), 200
