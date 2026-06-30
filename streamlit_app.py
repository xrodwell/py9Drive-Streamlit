import streamlit as st
import os
import io
import time
from app import create_app, db
from app.models.user import User
from app.models.file import File
from app.services.auth_service import AuthService
from app.services.drive_service import DriveService
from app.services.file_service import FileService

flask_app = create_app()

CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    :root {
        --primary: #4f46e5;
        --primary-light: #818cf8;
        --primary-dark: #3730a3;
        --bg: #f8fafc;
        --card: #ffffff;
        --border: #e2e8f0;
        --text: #1e293b;
        --text-secondary: #64748b;
        --text-muted: #94a3b8;
        --success: #10b981;
        --warning: #f59e0b;
        --danger: #ef4444;
        --sidebar-bg: linear-gradient(180deg, #312e81 0%, #1e1b4b 100%);
    }

    .stApp {
        font-family: 'Inter', sans-serif;
        background: var(--bg);
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: var(--sidebar-bg);
    }
    section[data-testid="stSidebar"] * {
        color: #e0e7ff !important;
    }
    section[data-testid="stSidebar"] .stRadio label {
        padding: 10px 14px;
        border-radius: 10px;
        transition: all 0.2s;
        margin-bottom: 2px;
    }
    section[data-testid="stSidebar"] .stRadio label:hover {
        background: rgba(255,255,255,0.1);
    }
    section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label[data-baseweb="radio"]:has(input:checked) {
        background: rgba(255,255,255,0.15) !important;
        border-radius: 10px;
    }

    /* Hide branding */
    #MainMenu, footer { visibility: hidden; }
    header[data-testid="stHeader"] {
        background: rgba(248,250,252,0.9);
        backdrop-filter: blur(12px);
    }

    /* Page header */
    .page-header {
        margin-bottom: 32px;
    }
    .page-title {
        font-size: 2em;
        font-weight: 800;
        color: var(--text);
        letter-spacing: -0.02em;
        margin-bottom: 4px;
    }
    .page-subtitle {
        color: var(--text-muted);
        font-size: 0.95em;
    }

    /* Stat cards */
    .stat-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 16px;
        margin-bottom: 28px;
    }
    .stat-card {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 24px;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    .stat-icon { font-size: 1.6em; margin-bottom: 8px; }
    .stat-value {
        font-size: 2em;
        font-weight: 800;
        color: var(--text);
        letter-spacing: -0.02em;
    }
    .stat-label {
        color: var(--text-muted);
        font-size: 0.8em;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-top: 4px;
    }

    /* File table using columns */
    .table-container {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 16px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        padding-bottom: 8px;
    }
    .table-header {
        display: flex;
        padding: 12px 24px;
        background: #f1f5f9;
        font-size: 0.75em;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: var(--text-muted);
        border-bottom: 1px solid var(--border);
        border-radius: 16px 16px 0 0;
        margin-bottom: 8px;
    }
    
    /* Table pseudo-rows via specific wrapper if possible. Since we can't easily scope st.columns in CSS without unstable classes, 
       we keep it simple with padding/margins inline in render_file_table */
    .file-row-bg {
        background: var(--card);
        border-bottom: 1px solid var(--border);
    }
    .file-row-bg:hover {
        background: #f8fafc;
    }
    
    .file-row-wrapper {
        padding: 8px 0;
    }
    .file-name-cell {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .file-icon-wrap {
        width: 36px;
        height: 36px;
        border-radius: 10px;
        background: #f1f5f9;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.1em;
        flex-shrink: 0;
    }
    .file-name {
        font-weight: 600;
        color: var(--text);
        font-size: 0.92em;
    }
    .file-date {
        color: var(--text-muted);
        font-size: 0.78em;
    }
    .file-size {
        color: var(--text-secondary);
        font-size: 0.88em;
        text-align: right;
        padding-right: 16px;
    }
    
    /* Delete button */
    .stButton > button[kind="secondary"] {
        width: 100%;
        border-radius: 8px;
        color: var(--danger);
        border-color: #fca5a5;
        background: transparent;
        padding: 4px 12px;
        min-height: 36px;
    }
    .stButton > button[kind="secondary"]:hover {
        background: #fef2f2;
        border-color: var(--danger);
        color: var(--danger);
    }
    .stButton > button p {
        font-size: 0.9em;
    }
    
    /* Expander text color fix */
    .streamlit-expanderHeader {
        color: var(--text) !important;
        font-weight: 600;
        background-color: var(--card) !important;
        border: 1px solid var(--border);
        border-radius: 12px;
    }
    [data-testid="stExpander"] {
        border: none !important;
        background: transparent !important;
    }
    [data-testid="stExpander"] details summary p {
        color: var(--text) !important;
        font-weight: 600;
        font-size: 1.05em;
    }

    /* Quota card */
    .quota-card {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 24px 28px;
        margin-bottom: 16px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    .quota-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 16px;
    }
    .quota-email {
        font-weight: 700;
        color: var(--text);
        font-size: 1.05em;
    }
    .quota-synced {
        color: var(--text-muted);
        font-size: 0.8em;
    }
    .quota-bar-bg {
        background: #e2e8f0;
        border-radius: 999px;
        height: 10px;
        overflow: hidden;
    }
    .quota-bar-fill {
        height: 100%;
        border-radius: 999px;
        transition: width 0.6s ease;
    }
    .qbar-green { background: linear-gradient(90deg, #22c55e, #10b981); }
    .qbar-yellow { background: linear-gradient(90deg, #f59e0b, #d97706); }
    .qbar-red { background: linear-gradient(90deg, #ef4444, #dc2626); }
    .quota-stats {
        display: flex;
        justify-content: space-between;
        margin-top: 10px;
        font-size: 0.85em;
        color: var(--text-secondary);
    }
    .quota-stats strong { color: var(--text); }

    /* Account card */
    .account-card {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 20px 24px;
        margin-bottom: 12px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    .account-info {
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .account-avatar {
        width: 44px;
        height: 44px;
        border-radius: 12px;
        background: linear-gradient(135deg, #818cf8, #6366f1);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.2em;
        color: white;
    }
    .account-email { font-weight: 600; color: var(--text); font-size: 0.95em; }
    .account-synced { color: var(--text-muted); font-size: 0.8em; margin-top: 2px; }

    /* Empty state */
    .empty-state {
        text-align: center;
        padding: 80px 20px;
        color: var(--text-muted);
    }
    .empty-icon {
        font-size: 3.5em;
        margin-bottom: 16px;
        opacity: 0.6;
    }
    .empty-title {
        font-size: 1.2em;
        font-weight: 700;
        color: var(--text-secondary);
        margin-bottom: 6px;
    }
    .empty-desc { font-size: 0.9em; }

    /* Button overrides */
    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.2s;
    }
    .stTextInput > div > div > input {
        border-radius: 12px;
        border: 1px solid var(--border);
        padding: 10px 16px;
    }
    .stTextInput > div > div > input:focus {
        border-color: var(--primary);
        box-shadow: 0 0 0 3px rgba(79,70,229,0.1);
    }

    /* Connect button */
    .connect-btn {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 12px 28px;
        background: var(--primary);
        color: white !important;
        border-radius: 12px;
        text-decoration: none;
        font-weight: 600;
        font-size: 0.95em;
        transition: all 0.2s;
        box-shadow: 0 2px 8px rgba(79,70,229,0.25);
    }
    .connect-btn:hover {
        background: var(--primary-dark);
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(79,70,229,0.35);
    }

    /* Sidebar storage widget */
    .sidebar-storage {
        padding: 16px;
        background: rgba(255,255,255,0.08);
        border-radius: 12px;
        backdrop-filter: blur(4px);
    }
    .sidebar-storage-label {
        font-size: 0.7em;
        opacity: 0.6;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 8px;
    }
    .sidebar-storage-value {
        font-size: 0.9em;
        font-weight: 600;
        margin-bottom: 10px;
    }
    .sidebar-bar-bg {
        background: rgba(255,255,255,0.15);
        border-radius: 99px;
        height: 6px;
        overflow: hidden;
    }
    .sidebar-bar-fill {
        height: 100%;
        border-radius: 99px;
    }
    .sidebar-accounts {
        font-size: 0.72em;
        opacity: 0.45;
        margin-top: 6px;
    }
</style>
"""

def format_bytes(size):
    if not size:
        return "0 B"
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} PB"

def get_file_icon(name, is_folder=False):
    if is_folder:
        return "📁"
    ext = name.rsplit('.', 1)[-1].lower() if '.' in name else ''
    icons = {
        'pdf': '📕', 'doc': '📘', 'docx': '📘', 'xls': '📗', 'xlsx': '📗',
        'ppt': '📙', 'pptx': '📙', 'jpg': '🖼️', 'jpeg': '🖼️', 'png': '🖼️',
        'gif': '🖼️', 'mp4': '🎬', 'mp3': '🎵', 'zip': '📦', 'rar': '📦',
        'py': '🐍', 'js': '📜', 'html': '🌐', 'css': '🎨', 'txt': '📝',
    }
    return icons.get(ext, '📄')

def render_file_table(files, file_service, user_id):
    st.markdown("""
        <div style="background: white; border: 1px solid #e2e8f0; border-radius: 16px; padding-bottom: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.04);">
            <div style="display: flex; padding: 12px 24px; background: #f1f5f9; font-size: 0.75em; font-weight: 600; text-transform: uppercase; letter-spacing: 0.06em; color: #94a3b8; border-bottom: 1px solid #e2e8f0; border-radius: 16px 16px 0 0; margin-bottom: 8px;">
                <div style="flex: 1;">NAME</div>
                <div style="width: 120px; text-align: right; margin-right: 40px;">SIZE</div>
                <div style="width: 100px; text-align: center;">ACTIONS</div>
            </div>
    """, unsafe_allow_html=True)
    
    for f in files:
        icon = get_file_icon(f.name, f.is_folder)
        size_str = format_bytes(f.size_bytes) if not f.is_folder else "—"
        created = f.created_at.strftime('%d %b %Y') if f.created_at else ""
        
        col_name, col_size, col_act = st.columns([5, 1.5, 1])
        
        with col_name:
            st.markdown(f"""
                <div style="display: flex; align-items: center; gap: 12px; padding-left: 24px; padding-top: 4px;">
                    <div style="width: 36px; height: 36px; border-radius: 10px; background: #f1f5f9; display: flex; align-items: center; justify-content: center; font-size: 1.1em; flex-shrink: 0;">{icon}</div>
                    <div>
                        <div style="font-weight: 600; color: #1e293b; font-size: 0.92em;">{f.name}</div>
                        <div style="color: #94a3b8; font-size: 0.78em;">{created}</div>
                    </div>
                </div>
            """, unsafe_allow_html=True)
            
        with col_size:
            st.markdown(f'<div style="color: #64748b; font-size: 0.88em; text-align: right; margin-top: 12px;">{size_str}</div>', unsafe_allow_html=True)
            
        with col_act:
            st.markdown('<div style="margin-top: 4px;"></div>', unsafe_allow_html=True)
            if st.button("🗑️ Delete", key=f"del_{f.id}", use_container_width=True):
                try:
                    file_service.delete(f.id, user_id)
                    st.rerun()
                except Exception as e:
                    st.error(str(e))
        
        st.markdown("<hr style='margin: 8px 24px; border-color: #f1f5f9;'>", unsafe_allow_html=True)
                        
    st.markdown("</div>", unsafe_allow_html=True)

def main():
    st.set_page_config(page_title="py9Drive", layout="wide", page_icon="🚀")
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    with flask_app.app_context():
        db.create_all()

        auth_service = AuthService()
        drive_service = DriveService()
        file_service = FileService()

        default_user = User.query.first()
        if not default_user:
            try:
                user_info = auth_service.register("student@9drive.local", "password123")
                default_user = User.query.get(user_info["id"])
            except Exception:
                from app.repositories.user_repository import UserRepository
                user_repo = UserRepository(db.session)
                default_user = user_repo.create("student@9drive.local", "password123")

        user_id = default_user.id
        user_email = default_user.email

        if 'current_folder_id' not in st.session_state:
            st.session_state['current_folder_id'] = None

        if 'uploader_key' not in st.session_state:
            st.session_state['uploader_key'] = 0

        query_params = st.query_params
        if "code" in query_params:
            code = query_params["code"]
            try:
                drive_service.handle_callback(code, user_id)
                st.query_params.clear()
                st.success("Google Drive account connected successfully!")
                time.sleep(1.5)
                st.rerun()
            except Exception as e:
                st.error(f"Failed to connect account: {e}")
                st.query_params.clear()

        # Sidebar
        with st.sidebar:
            st.markdown("""
                <div style="padding: 8px 0 20px 0;">
                    <span style="font-size: 1.8em; font-weight: 800; letter-spacing: -0.02em;">py9Drive</span>
                    <br>
                    <span style="font-size: 0.78em; opacity: 0.5;">Storage Gateway</span>
                </div>
            """, unsafe_allow_html=True)
            st.markdown("---")

            menu = st.radio(
                "Menu",
                ["📂 All Files", "📊 Quota Tracker", "⚙️ Settings"],
                label_visibility="collapsed"
            )

            st.markdown("---")

            accounts = drive_service.account_repo.find_by_user(user_id)
            total_used = sum((a.quota_used_bytes or 0) for a in accounts)
            total_cap = sum((a.quota_total_bytes or 15*1024**3) for a in accounts)

            if accounts:
                pct = min(1.0, total_used / total_cap) if total_cap > 0 else 0
                bar_color = "#22c55e" if pct < 0.7 else ("#f59e0b" if pct < 0.9 else "#ef4444")
                st.markdown(f"""
                    <div class="sidebar-storage">
                        <div class="sidebar-storage-label">Total Storage</div>
                        <div class="sidebar-storage-value">{format_bytes(total_used)} / {format_bytes(total_cap)}</div>
                        <div class="sidebar-bar-bg">
                            <div class="sidebar-bar-fill" style="width:{pct*100:.1f}%;background:{bar_color};"></div>
                        </div>
                        <div class="sidebar-accounts">{len(accounts)} account(s) connected</div>
                    </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("""
                    <div class="sidebar-storage" style="text-align:center;">
                        <div style="font-size:0.85em;opacity:0.5;">No accounts connected</div>
                    </div>
                """, unsafe_allow_html=True)

            st.markdown(f"""
                <div style="position:absolute;bottom:16px;left:16px;right:16px;font-size:0.7em;opacity:0.35;">
                    {user_email}
                </div>
            """, unsafe_allow_html=True)

        # Main Content
        if menu == "📂 All Files":
            st.markdown("""
                <div class="page-header">
                    <div class="page-title">All Files</div>
                    <div class="page-subtitle">Manage your Google Drive files from one place</div>
                </div>
            """, unsafe_allow_html=True)

            all_files = file_service.list_files(user_id, None)
            total_files = len([f for f in all_files if not f.is_folder]) if all_files else 0
            total_folders = len([f for f in all_files if f.is_folder]) if all_files else 0
            total_size = sum(f.size_bytes or 0 for f in all_files if not f.is_folder) if all_files else 0

            st.markdown(f"""
                <div class="stat-grid">
                    <div class="stat-card">
                        <div class="stat-icon">📄</div>
                        <div class="stat-value">{total_files}</div>
                        <div class="stat-label">Files</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-icon">📁</div>
                        <div class="stat-value">{total_folders}</div>
                        <div class="stat-label">Folders</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-icon">💾</div>
                        <div class="stat-value">{format_bytes(total_size)}</div>
                        <div class="stat-label">Total Size</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-icon">☁️</div>
                        <div class="stat-value">{len(accounts)}</div>
                        <div class="stat-label">Accounts</div>
                    </div>
                </div>
            """, unsafe_allow_html=True)

            col_search, col_sync = st.columns([5, 1])
            with col_search:
                search_query = st.text_input("Search files...", placeholder="Type filename...", label_visibility="collapsed")
            with col_sync:
                if st.button("🔄 Sync All", use_container_width=True):
                    if not accounts:
                        st.warning("No accounts connected.")
                    else:
                        with st.spinner("Syncing..."):
                            for acc in accounts:
                                drive_service.sync_quota(acc.id)
                                drive_service.sync_files_from_drive(acc.id)
                        st.success("Synced!")
                        st.rerun()

            with st.expander("⬆️ Upload New Files", expanded=False):
                st.markdown("<div style='padding: 8px 0;'>", unsafe_allow_html=True)
                uploaded_files = st.file_uploader("Choose files to upload", accept_multiple_files=True, key=f"uploader_{st.session_state['uploader_key']}")
                action = st.selectbox("On conflict:", ["Skip", "Replace", "Rename (keep both)"])
                
                if uploaded_files and st.button("🚀 Start Upload", type="primary", use_container_width=True):
                    upload_action = None
                    if action == "Replace":
                        upload_action = "replace"
                    elif action == "Rename (keep both)":
                        upload_action = "rename"

                    for uploaded_file in uploaded_files:
                        try:
                            existing_file = db.session.query(File).filter_by(
                                user_id=user_id, name=uploaded_file.name
                            ).first()

                            if existing_file and not upload_action:
                                st.warning(f"'{uploaded_file.name}' exists. Change conflict action.")
                                continue

                            file_content = uploaded_file.read()
                            file_size = len(file_content)
                            account = drive_service.pick_account(user_id, file_size)

                            if existing_file and upload_action == 'replace':
                                try:
                                    drive_service.delete_from_drive(existing_file.google_file_id, existing_file.account_id)
                                except:
                                    pass
                                google_file_id = drive_service.stream_upload(io.BytesIO(file_content), account.id, uploaded_file.name)
                                file_service.file_repo.update(existing_file.id, {
                                    "google_file_id": google_file_id,
                                    "size_bytes": file_size,
                                    "account_id": account.id
                                })
                                st.success(f"Replaced: {uploaded_file.name}")
                            else:
                                final_name = uploaded_file.name
                                if existing_file and upload_action == 'rename':
                                    name_parts = uploaded_file.name.rsplit('.', 1)
                                    if len(name_parts) > 1:
                                        final_name = f"{name_parts[0]}_{int(time.time())}.{name_parts[1]}"
                                    else:
                                        final_name = f"{uploaded_file.name}_{int(time.time())}"

                                google_file_id = drive_service.stream_upload(io.BytesIO(file_content), account.id, final_name)
                                file_service.file_repo.create({
                                    "user_id": user_id,
                                    "account_id": account.id,
                                    "google_file_id": google_file_id,
                                    "name": final_name,
                                    "mime_type": uploaded_file.type,
                                    "size_bytes": file_size,
                                })
                                st.success(f"Uploaded: {final_name}")
                        except Exception as e:
                            st.error(f"{uploaded_file.name}: {e}")
                    
                    # Clear uploader after successful upload
                    st.session_state['uploader_key'] += 1
                    st.rerun()

            if search_query:
                files = file_service.file_repo.search(user_id, search_query)
            else:
                files = file_service.list_files(user_id, st.session_state['current_folder_id'])

            if not files:
                st.markdown("""
                    <div class="empty-state">
                        <div class="empty-icon">📭</div>
                        <div class="empty-title">No files yet</div>
                        <div class="empty-desc">Connect a Google Drive account and sync, or upload files to get started.</div>
                    </div>
                """, unsafe_allow_html=True)
            else:
                render_file_table(files, file_service, user_id)

        elif menu == "📊 Quota Tracker":
            st.markdown("""
                <div class="page-header">
                    <div class="page-title">Quota Tracker</div>
                    <div class="page-subtitle">Monitor storage usage across all connected Google Drive accounts</div>
                </div>
            """, unsafe_allow_html=True)

            if not accounts:
                st.markdown("""
                    <div class="empty-state">
                        <div class="empty-icon">📡</div>
                        <div class="empty-title">No accounts connected</div>
                        <div class="empty-desc">Go to Settings to connect your Google Drive account.</div>
                    </div>
                """, unsafe_allow_html=True)
            else:
                for acc in accounts:
                    used = acc.quota_used_bytes or 0
                    total = acc.quota_total_bytes or 15 * 1024**3
                    pct = min(1.0, used / total) if total > 0 else 0
                    pct_display = pct * 100

                    if pct < 0.7:
                        bar_class = "qbar-green"
                    elif pct < 0.9:
                        bar_class = "qbar-yellow"
                    else:
                        bar_class = "qbar-red"

                    synced_str = acc.last_synced_at.strftime('%d %b %Y, %H:%M') if acc.last_synced_at else 'Never'

                    st.markdown(f"""
                        <div class="quota-card">
                            <div class="quota-top">
                                <span class="quota-email">{acc.google_email}</span>
                                <span class="quota-synced">Last synced: {synced_str}</span>
                            </div>
                            <div class="quota-bar-bg">
                                <div class="quota-bar-fill {bar_class}" style="width:{pct_display:.1f}%;"></div>
                            </div>
                            <div class="quota-stats">
                                <span><strong>{format_bytes(used)}</strong> used of <strong>{format_bytes(total)}</strong> ({pct_display:.1f}%)</span>
                                <span>Free: <strong>{format_bytes(total - used)}</strong></span>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)

                    if st.button(f"Sync {acc.google_email}", key=f"sync_{acc.id}"):
                        with st.spinner("Syncing..."):
                            drive_service.sync_quota(acc.id)
                            drive_service.sync_files_from_drive(acc.id)
                        st.success("Quota updated!")
                        st.rerun()

        elif menu == "⚙️ Settings":
            st.markdown("""
                <div class="page-header">
                    <div class="page-title">Settings</div>
                    <div class="page-subtitle">Manage connected Google Drive accounts</div>
                </div>
            """, unsafe_allow_html=True)

            if accounts:
                for acc in accounts:
                    synced_str = acc.last_synced_at.strftime('%d %b %Y, %H:%M') if acc.last_synced_at else 'Never'
                    initial = acc.google_email[0].upper() if acc.google_email else "?"

                    st.markdown(f"""
                        <div class="account-card">
                            <div class="account-info">
                                <div class="account-avatar">{initial}</div>
                                <div>
                                    <div class="account-email">{acc.google_email}</div>
                                    <div class="account-synced">Last synced: {synced_str}</div>
                                </div>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)

                    if st.button(f"Disconnect {acc.google_email}", key=f"disc_{acc.id}"):
                        drive_service.account_repo.delete(acc.id)
                        st.success("Account disconnected.")
                        st.rerun()
            else:
                st.markdown("""
                    <div class="empty-state">
                        <div class="empty-icon">🔌</div>
                        <div class="empty-title">No accounts connected</div>
                        <div class="empty-desc">Click the button below to link your Google Drive account.</div>
                    </div>
                """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            try:
                connect_url = drive_service.get_connect_url(user_id)
                st.markdown(
                    f'<a href="{connect_url}" target="_self" class="connect-btn">🔌 Connect Google Drive Account</a>',
                    unsafe_allow_html=True
                )
            except Exception as e:
                st.error(f"Could not generate OAuth link: {e}")

if __name__ == "__main__":
    main()
