from app.repositories.account_repository import ConnectedAccountRepository
from app.repositories.file_repository import FileRepository
from app.models.connected_account import ConnectedAccount
from app.models.file import File
from app.utils.encryption import FernetEncryption
from config import Config


class DriveService:
    def __init__(self, db_session=None):
        from app import db
        self.db_session = db_session or db.session
        self.account_repo = ConnectedAccountRepository(self.db_session)
        self.file_repo = FileRepository()
        self.encryption = FernetEncryption()

    def get_connect_url(self, user_id: int) -> str:
        from urllib.parse import urlencode
        params = {
            "client_id": Config.GOOGLE_CLIENT_ID,
            "redirect_uri": Config.GOOGLE_REDIRECT_URI,
            "response_type": "code",
            "scope": "https://www.googleapis.com/auth/drive https://www.googleapis.com/auth/userinfo.email",
            "access_type": "offline",
            "prompt": "consent",
        }
        return f"https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}"

    def handle_callback(self, code: str, user_id: int) -> ConnectedAccount:
        import json
        from urllib.request import Request, urlopen
        from urllib.parse import urlencode


        token_url = "https://oauth2.googleapis.com/token"
        data = urlencode({
            "code": code,
            "client_id": Config.GOOGLE_CLIENT_ID,
            "client_secret": Config.GOOGLE_CLIENT_SECRET,
            "redirect_uri": Config.GOOGLE_REDIRECT_URI,
            "grant_type": "authorization_code",
        }).encode()

        req = Request(token_url, data=data, method="POST")
        with urlopen(req) as res:
            tokens = json.loads(res.read().decode())

        access_token = tokens.get("access_token")
        refresh_token = tokens.get("refresh_token")
        

        info_req = Request("https://www.googleapis.com/oauth2/v2/userinfo")
        info_req.add_header("Authorization", f"Bearer {access_token}")
        with urlopen(info_req) as res:
            user_info = json.loads(res.read().decode())
        
        google_email = user_info.get("email")

        account = self.account_repo.create({
            "user_id": user_id,
            "google_email": google_email,
            "access_token": self.encryption.encrypt(access_token),
            "refresh_token": self.encryption.encrypt(refresh_token) if refresh_token else None,
            "quota_total_bytes": 0,
            "quota_used_bytes": 0
        })

        self.sync_quota(account.id)
        return account

    def _get_google_email(self, credentials):
        from googleapiclient.discovery import build
        service = build("oauth2", "v2", credentials=credentials)
        user_info = service.userinfo().get().execute()
        return user_info["email"]

    def sync_quota(self, account_id: int) -> None:
        from googleapiclient.discovery import build
        account = self.account_repo.find_by_id(account_id)
        if not account:
            return

        creds = self._build_credentials(account)
        service = build("drive", "v3", credentials=creds)
        about = service.about().get(fields="storageQuota").execute()
        quota = about.get("storageQuota", {})

        self.account_repo.update_quota(
            account_id,
            int(quota.get("usage", 0)),
            int(quota.get("limit", 0))
        )

    def pick_account(self, user_id: int, file_size: int) -> ConnectedAccount:
        accounts = self.account_repo.find_by_user(user_id)
        valid = [
            a for a in accounts
            if (a.quota_total_bytes - a.quota_used_bytes) >= file_size
        ]
        if not valid:
            raise ValueError("No connected account has enough space")
        return max(valid, key=lambda a: (a.quota_total_bytes - a.quota_used_bytes))

    def _get_or_create_app_folder(self, service) -> str:
        query = "name = 'py9drive' and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
        response = service.files().list(q=query, spaces='drive', fields='files(id)').execute()
        files = response.get('files', [])
        
        if files:
            return files[0].get('id')
        

        folder_metadata = {
            'name': 'py9drive',
            'mimeType': 'application/vnd.google-apps.folder'
        }
        folder = service.files().create(body=folder_metadata, fields='id').execute()
        return folder.get('id')

    def stream_upload(self, file_stream, account_id: int, filename: str) -> str:
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaIoBaseUpload

        account = self.account_repo.find_by_id(account_id)
        if not account:
            raise ValueError("Account not found")

        creds = self._build_credentials(account)
        service = build("drive", "v3", credentials=creds)

        folder_id = self._get_or_create_app_folder(service)

        file_metadata = {
            "name": filename,
            "parents": [folder_id]
        }
        media = MediaIoBaseUpload(file_stream, mimetype="application/octet-stream", resumable=True)
        uploaded_file = service.files().create(body=file_metadata, media_body=media, fields="id").execute()

        return uploaded_file.get("id")

    def sync_files_from_drive(self, account_id: int) -> list[File]:
        from googleapiclient.discovery import build
        account = self.account_repo.find_by_id(account_id)
        if not account:
            return []

        creds = self._build_credentials(account)
        service = build("drive", "v3", credentials=creds)

        folder_id = self._get_or_create_app_folder(service)

        query = f"'{folder_id}' in parents and trashed = false"
        page_token = None
        drive_google_ids = set()
        synced_files = []


        while True:
            response = service.files().list(
                q=query,
                spaces="drive",
                fields="nextPageToken, files(id, name, mimeType, size, createdTime)",
                pageToken=page_token,
            ).execute()

            for drive_file in response.get("files", []):
                google_id = drive_file["id"]
                drive_google_ids.add(google_id)
                
                existing = self.file_repo.find_by_google_id(google_id)
                if not existing:
                    from datetime import datetime
                    created_at_str = drive_file.get("createdTime").replace('Z', '')
                    created_at = datetime.fromisoformat(created_at_str)

                    new_file = self.file_repo.create({
                        "user_id": account.user_id,
                        "account_id": account.id,
                        "google_file_id": google_id,
                        "name": drive_file["name"],
                        "mime_type": drive_file.get("mimeType", "application/octet-stream"),
                        "size_bytes": int(drive_file.get("size", 0)) if drive_file.get("size") else 0,
                        "created_at": created_at,
                        "is_folder": drive_file.get("mimeType") == "application/vnd.google-apps.folder"
                    })
                    synced_files.append(new_file)

            page_token = response.get("nextPageToken")
            if not page_token:
                break


        from app.models.file import File
        local_files = self.db_session.query(File).filter_by(account_id=account.id).all()
        for local_file in local_files:
            if local_file.google_file_id not in drive_google_ids:
                self.file_repo.delete(local_file.id)

        return synced_files

    def get_download_url(self, file_id: int) -> str:
        from googleapiclient.discovery import build
        file = self.file_repo.find_by_id(file_id)
        if not file:
            raise ValueError("File not found")

        account = self.account_repo.find_by_id(file.account_id)
        if not account:
            raise ValueError("Account not found")

        creds = self._build_credentials(account)
        service = build("drive", "v3", credentials=creds)

        request = service.files().export_media(
            fileId=file.google_file_id,
            mimeType=file.mime_type,
        )
        return request.uri

    def delete_from_drive(self, google_file_id: str, account_id: int) -> None:
        from googleapiclient.discovery import build
        account = self.account_repo.find_by_id(account_id)
        if not account:
            return

        creds = self._build_credentials(account)
        service = build("drive", "v3", credentials=creds)
        service.files().delete(fileId=google_file_id).execute()

    def _build_credentials(self, account: ConnectedAccount):
        from google.oauth2.credentials import Credentials
        access_token = self.encryption.decrypt(account.access_token)
        refresh_token = None
        if account.refresh_token:
            refresh_token = self.encryption.decrypt(account.refresh_token)

        return Credentials(
            token=access_token,
            refresh_token=refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=Config.GOOGLE_CLIENT_ID,
            client_secret=Config.GOOGLE_CLIENT_SECRET,
        )
