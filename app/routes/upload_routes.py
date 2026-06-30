from flask import Blueprint, request, jsonify, g
from app.services.file_service import FileService
from app.services.drive_service import DriveService
from app.utils.auth_middleware import require_auth
from app.models.file import File
import io

upload_bp = Blueprint("uploads", __name__, url_prefix="/uploads")
file_service = FileService()
drive_service = DriveService()

@upload_bp.route("", methods=["POST"])
@require_auth
def upload_file():
    user = g.current_user
    if 'file' not in request.files:
        return jsonify({"error": "No file part in the request"}), 400


    files = request.files.getlist('file')

    action = request.form.get('action') 

    results = []
    
    for file in files:
        if file.filename == '':
            continue

        filename = file.filename
        mime_type = file.content_type
        
        try:
            from app import db

            existing_file = db.session.query(File).filter_by(
                user_id=user.id, name=filename
            ).first()

            if existing_file and not action:
                results.append({
                    "name": filename,
                    "status": "conflict",
                    "message": "File with this name already exists"
                })
                continue

            file_content = file.read()
            file_size = len(file_content)
            

            account = drive_service.pick_account(user.id, file_size)

            if existing_file and action == 'replace':

                try:
                    drive_service.delete_from_drive(existing_file.google_file_id, existing_file.account_id)
                except: pass

                google_file_id = drive_service.stream_upload(io.BytesIO(file_content), account.id, filename)

                file_service.file_repo.update(existing_file.id, {
                    "google_file_id": google_file_id,
                    "size_bytes": file_size,
                    "account_id": account.id
                })
                results.append({"name": filename, "status": "replaced"})
            
            else:
                final_filename = filename
                if existing_file and action == 'rename':
                    import time
                    name_parts = filename.rsplit('.', 1)
                    if len(name_parts) > 1:
                        final_filename = f"{name_parts[0]}_{int(time.time())}.{name_parts[1]}"
                    else:
                        final_filename = f"{filename}_{int(time.time())}"


                google_file_id = drive_service.stream_upload(io.BytesIO(file_content), account.id, final_filename)
                

                file_service.file_repo.create({
                    "user_id": user.id,
                    "account_id": account.id,
                    "google_file_id": google_file_id,
                    "name": final_filename,
                    "mime_type": mime_type,
                    "size_bytes": file_size,
                })
                results.append({"name": final_filename, "status": "uploaded"})

        except Exception as e:
            results.append({"name": filename, "status": "error", "message": str(e)})

    return jsonify({"results": results}), 200
