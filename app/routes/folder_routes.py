from flask import Blueprint, request, jsonify, g
from app.services.folder_service import FolderService
from app.utils.auth_middleware import require_auth

folder_bp = Blueprint("folders", __name__, url_prefix="/folders")
folder_service = FolderService()


@folder_bp.route("", methods=["GET"])
@require_auth
def list_folders():
    user = g.current_user
    folders = folder_service.list_folders(user.id)
    return jsonify([
        {
            "id": f.id,
            "name": f.name,
            "created_at": f.created_at.isoformat() if f.created_at else None,
        }
        for f in folders
    ]), 200


@folder_bp.route("/recent", methods=["GET"])
@require_auth
def recent_folders():
    user = g.current_user
    limit = request.args.get("limit", default=5, type=int)
    folders = folder_service.get_recent(user.id, limit)
    return jsonify([
        {
            "id": f.id,
            "name": f.name,
            "created_at": f.created_at.isoformat() if f.created_at else None,
        }
        for f in folders
    ]), 200


@folder_bp.route("", methods=["POST"])
@require_auth
def create_folder():
    user = g.current_user
    data = request.get_json() or {}
    name = data.get("name")
    if not name:
        return jsonify({"error": "Folder name required"}), 400
    
    try:
        folder = folder_service.create(name, user.id)
        return jsonify({"id": folder.id, "name": folder.name}), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@folder_bp.route("/<int:folder_id>", methods=["DELETE"])
@require_auth
def delete_folder(folder_id):
    user = g.current_user
    try:
        folder_service.delete(folder_id, user.id)
        return jsonify({"message": "Folder deleted"}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
