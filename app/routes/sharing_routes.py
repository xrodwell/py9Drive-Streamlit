from flask import Blueprint, request, jsonify, g
from app.services.sharing_service import SharingService
from app.utils.auth_middleware import require_auth

sharing_bp = Blueprint("sharing", __name__, url_prefix="/files")
sharing_service = SharingService()


@sharing_bp.route("/shared-links", methods=["GET"])
@require_auth
def list_shared_links():
    user = g.current_user
    shared_data = sharing_service.list_shared_files(user.id)

    return jsonify([
        {
            "id": f.id,
            "name": f.name,
            "share_url": f"/files/preview/{sl.token_hash}",
            "created_at": f.created_at.isoformat() if f.created_at else None,
        }
        for f, sl in shared_data
    ]), 200


@sharing_bp.route("/<int:file_id>/share", methods=["POST"])
@require_auth
def share_file(file_id):
    user = g.current_user
    try:
        share_url = sharing_service.share(file_id, user.id)
        return jsonify({"share_url": share_url}), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@sharing_bp.route("/<int:file_id>/share", methods=["DELETE"])
@require_auth
def unshare_file(file_id):
    user = g.current_user
    try:
        sharing_service.unshare(file_id, user.id)
        return jsonify({"message": "Share link revoked"}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@sharing_bp.route("/<int:file_id>/preview-token", methods=["POST"])
@require_auth
def generate_preview_token(file_id):
    user = g.current_user
    try:
        preview_url = sharing_service.generate_preview_token(file_id, user.id)
        return jsonify({"preview_url": preview_url}), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@sharing_bp.route("/preview/<string:token>", methods=["GET"])
def access_shared_file(token):
    try:
        file = sharing_service.get_file_from_share(token)
        drive_url = sharing_service.drive_service.get_view_url(file.id)
        return jsonify({"redirect_url": drive_url}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
