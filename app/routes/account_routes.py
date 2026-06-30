from flask import Blueprint, request, jsonify, g
from app.services.auth_service import AuthService
from app.services.drive_service import DriveService
from app.utils.auth_middleware import require_auth

account_bp = Blueprint("accounts", __name__, url_prefix="/connected-accounts")
auth_service = AuthService()
drive_service = DriveService()


@account_bp.route("", methods=["GET"])
@require_auth
def list_accounts():
    user = g.current_user
    accounts = drive_service.account_repo.find_by_user(user.id)
    return jsonify([
        {
            "id": a.id,
            "google_email": a.google_email,
            "quota_used_bytes": a.quota_used_bytes,
            "quota_total_bytes": a.quota_total_bytes,
            "last_synced_at": a.last_synced_at.isoformat() if a.last_synced_at else None,
        }
        for a in accounts
    ]), 200


@account_bp.route("/google/connect-url", methods=["GET"])
@require_auth
def connect_url():
    user = g.current_user
    url = drive_service.get_connect_url(user.id)
    return jsonify({"url": url}), 200


@account_bp.route("/google/callback", methods=["GET"])
def callback():
    code = request.args.get("code")
    if not code:
        return jsonify({"error": "Authorization code missing"}), 400
    
    from flask import redirect, url_for
    from app.models.user import User
    

    user = User.query.first()
    
    try:
        drive_service.handle_callback(code, user.id)
        return redirect("/")
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@account_bp.route("/<int:account_id>/sync-quota", methods=["POST"])
@require_auth
def sync_quota(account_id):
    user = g.current_user
    account = drive_service.account_repo.find_by_id(account_id)
    if not account or account.user_id != user.id:
        return jsonify({"error": "Account not found"}), 404
    drive_service.sync_quota(account_id)
    return jsonify({"message": "Quota synced"}), 200


@account_bp.route("/<int:account_id>", methods=["DELETE"])
@require_auth
def disconnect(account_id):
    user = g.current_user
    account = drive_service.account_repo.find_by_id(account_id)
    if not account or account.user_id != user.id:
        return jsonify({"error": "Account not found"}), 404
    drive_service.account_repo.delete(account_id)
    return jsonify({"message": "Account disconnected"}), 200
