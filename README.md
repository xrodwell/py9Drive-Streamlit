# py9Drive - Python OOP Storage Gateway

**py9Drive** adalah aplikasi web storage gateway yang dibangun menggunakan Python (Streamlit & SQLAlchemy). Proyek ini menerapkan prinsip-prinsip Pemrograman Berbasis Objek (OOP) seperti Enkapsulasi, Pewarisan, Polimorfisme, dan Abstraksi.

Aplikasi ini memungkinkan pengguna untuk menghubungkan beberapa akun Google Drive sekaligus, melacak kuota gabungan, dan mengelola file dalam satu dashboard. Setiap file yang diunggah akan otomatis disimpan ke dalam folder khusus bernama `py9drive` di Google Drive yang memiliki sisa kapasitas cukup.

## Fitur Utama
*   **Multi-Account Google Drive**: Hubungkan banyak akun Google Drive dalam satu dashboard.
*   **Smart Upload Routing**: Sistem otomatis memilih akun Google Drive yang memiliki ruang kosong cukup saat Anda melakukan upload.
*   **Direct Streaming Upload**: File di-stream langsung ke Google Drive API, sehingga tidak membebani penyimpanan server lokal.
*   **Quota Tracker**: Ringkasan total sisa dan penggunaan kapasitas penyimpanan gabungan dari semua akun Drive yang terhubung.
*   **Sync Drive**: Fitur sinkronisasi otomatis untuk membaca data file yang ada di folder `py9drive` di akun Google kamu.
*   **Simple UI Dashboard**: Dilengkapi dengan UI berbasis Streamlit untuk kemudahan penggunaan.

---

## Prasyarat
Sebelum menginstal aplikasi ini, pastikan Anda telah memiliki:
1. Python versi 3.8 atau yang lebih baru.
2. Kredensial OAuth 2.0 Google Cloud (Client ID & Client Secret) dengan **Google Drive API** yang sudah diaktifkan.

## Cara Mendapatkan Google Client ID & Secret ID

Untuk menjalankan aplikasi ini, Anda harus membuat kredensial di [Google Cloud Console](https://console.cloud.google.com/):

1. **Buat Project Baru**: Buka Google Cloud Console dan buat project baru (misal: "py9Drive").

2. **Aktifkan API**: Masuk ke API Library yang ada di dropdown APIs & Services, Cari **"Google Drive API"** di kolom pencarian dan klik **Enable**.

3. **Konfigurasi OAuth Consent Screen**:
   *   Masuk ke menu OAuth Consent Screen
   *   Di Overview, klik Get Started
   *   Isi nama aplikasi dan email dukungan.
   *   Pilih **External** sebagai Audience.
   *   Pada bagian Contact Information, masukkan email kamu.
   *   Ceklis di bagian I agree kemudian klik Create.
   *   Buka menu Audience.
   *   Klik Publish app, lalu Confirm.

4. **Buat Kredensial**:
   *   Buka menu **Credentials** -> **Klik titik tiga di samping Credentials** -> **Create Credentials** -> **OAuth client ID**.
   *   Pilih Application type: **Web application** dan beri nama.
   *   Tambahkan **Authorized redirect URIs**: `http://localhost:8501/` (default port Streamlit).
   *   Klik Create.

5. **Salin Kredensial**: Anda akan mendapatkan `Client ID` dan `Client Secret`. Masukkan nilai tersebut ke file `.env` di aplikasi Anda.

   

## Cara Dapat JWT Access Secret dan Token Encryption Key
   ```bash
   python -c "import secrets; print('JWT_ACCESS_SECRET=' + secrets.token_hex(32))"
   python -c "from cryptography.fernet import Fernet; print('TOKEN_ENCRYPTION_KEY=' + Fernet.generate_key().decode())"
   ```


## Cara Instalasi

### Untuk Linux / macOS

1. **Clone repository ini**
   ```bash
   git clone https://github.com/xrodwell/Py9Drive
   cd Py9Drive
   ```

2. **Buat dan aktifkan Virtual Environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install Dependensi**
   ```bash
   pip install -r requirements.txt
   ```
   
4. **Konfigurasi Environment Variables**
   Salin file `.env.example` menjadi `.env` lalu isi dengan data Anda.
   ```bash
   cp .env.example .env
   ```
   *Penting:* Isi `GOOGLE_CLIENT_ID` dan `GOOGLE_CLIENT_SECRET` dengan kredensial dari Google Cloud Console Anda. 

5. **Jalankan Aplikasi**
   ```bash
   streamlit run streamlit_app.py
   ```
   Aplikasi akan berjalan di `http://localhost:8501`. Database SQLite akan otomatis dibuat saat pertama kali dijalankan.

---

### Untuk Windows

1. **Clone repository ini**
   Buka Command Prompt atau PowerShell:
   ```cmd
   git clone https://github.com/xrodwell/Py9Drive
   cd Py9Drive
   ```

2. **Buat dan aktifkan Virtual Environment**
   ```cmd
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install Dependensi**
   ```cmd
   pip install -r requirements.txt
   ```
   
4. **Konfigurasi Environment Variables**
   Salin file `.env.example` menjadi `.env` lalu isi dengan data Anda.
   ```cmd
   copy .env.example .env
   ```
   *Penting:* Edit file `.env` (bisa menggunakan Notepad atau VSCode). Isi `GOOGLE_CLIENT_ID` dan `GOOGLE_CLIENT_SECRET` dengan kredensial dari Google Cloud Console Anda.

5. **Jalankan Aplikasi**
   ```cmd
   streamlit run streamlit_app.py
   ```
   Aplikasi akan berjalan di `http://localhost:8501`. Database SQLite akan otomatis dibuat saat pertama kali dijalankan.

---

## Catatan Tambahan (Pengaturan Google OAuth)
* URL Redirect/Callback yang perlu didaftarkan di Google Cloud Console sesuaikan dengan `GOOGLE_REDIRECT_URI` di file `.env`.
