from flask import Blueprint, request, jsonify, g, send_file
from app.services.file_service import FileService
from app.services.drive_service import DriveService
from app.utils.auth_middleware import require_auth
import io

file_bp = Blueprint("files", __name__, url_prefix="/files")
file_service = FileService()
drive_service = DriveService()


@file_bp.route("", methods=["GET"])
@require_auth
def list_files():
    user = g.current_user
    folder_id = request.args.get("folder_id", type=int)
    query = request.args.get("q")

    if query:
        files = file_service.file_repo.search(user.id, query)
    else:
        files = file_service.list_files(user.id, folder_id)

    return jsonify([
        {
            "id": f.id,
            "name": f.name,
            "mime_type": f.mime_type,
            "size_bytes": f.size_bytes,
            "folder_id": f.folder_id,
            "is_folder": f.is_folder,
            "created_at": f.created_at.isoformat() if f.created_at else None,
        }
        for f in files
    ]), 200


@file_bp.route("/<int:file_id>", methods=["GET"])
@require_auth
def get_file(file_id):
    user = g.current_user
    try:
        f = file_service.get_file(file_id, user.id)
        return jsonify({
            "id": f.id,
            "name": f.name,
            "mime_type": f.mime_type,
            "size_bytes": f.size_bytes,
            "google_file_id": f.google_file_id,
            "folder_id": f.folder_id,
        }), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 404


@file_bp.route("/<int:file_id>", methods=["PATCH"])
@require_auth
def update_file(file_id):
    user = g.current_user
    data = request.get_json() or {}
    new_name = data.get("name")
    target_folder_id = data.get("folder_id")

    try:
        if new_name:
            file_service.rename(file_id, new_name, user.id)
        if target_folder_id is not None:
            file_service.move(file_id, target_folder_id, user.id)
        return jsonify({"message": "File updated"}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@file_bp.route("/<int:file_id>", methods=["DELETE"])
@require_auth
def delete_file(file_id):
    user = g.current_user
    try:
        file_service.delete(file_id, user.id)
        return jsonify({"message": "File deleted"}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@file_bp.route("/<int:file_id>/view-url", methods=["GET"])
@require_auth
def view_url(file_id):
    user = g.current_user
    try:
        url = file_service.get_view_url(file_id, user.id)
        return jsonify({"url": url}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@file_bp.route("/sync-google", methods=["POST"])
@require_auth
def sync_google():
    user = g.current_user
    account_id = request.get_json().get("account_id")
    if not account_id:
        return jsonify({"error": "account_id required"}), 400
    
    files = drive_service.sync_files_from_drive(account_id)
    return jsonify({"synced_count": len(files)}), 200
