# Analisis Kinerja Penjualan dan Strategi Bisnis Perdagangan (Classicmodels & Northwind)

## Quick start
1. Instal database Classicmodels (https://www.mysqltutorial.org/getting-started-with-mysql/mysql-sample-database/) dan database Northwind versi MySQL (https://github.com/harryho/db-samples, folder `mysql`, file `northwind.sql`). Langkah impor ada di `database/petunjuk_import_database.md`.
2. Buat user MySQL khusus SELECT, misalnya `dashboard_reader`, untuk kedua database.
3. Salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml`, lalu atur username dan password.
4. `python -m venv .venv` lalu aktifkan environment.
5. `pip install -r requirements.txt`
6. `streamlit run app.py` (dashboard lengkap; jalankan dari folder yang berisi `app.py`).

## Isi proyek
- `app.py`: titik masuk aplikasi (konfigurasi halaman dan navigasi).
- `db.py`: SQLAlchemy Engine, pembaca query berparameter, & cache.
- `pages/01_hello_streamlit.py`: beranda (identitas kelompok, deskripsi database, ERD, definisi KPI).
- `pages/02_classicmodels.py`: dashboard Database 1 (Classicmodels), termasuk tab Tabel Database (struktur dan isi tabel asli).
- `pages/03_northwind.py`: dashboard Database 2 (Northwind), termasuk tab Tabel Database.
- `queries/`: file query SQL yang dipakai dashboard (12 query Classicmodels, 13 query Northwind, dan query opsi filter).
- `sql/eksplorasi.sql`: kueri eksplorasi & audit.
- `database/petunjuk_import_database.md`: petunjuk impor database.
- `.streamlit/secrets.toml.example`: template koneksi.

**Penting:** jangan commit file `.streamlit/secrets.toml` atau password. Dashboard mengakses server MySQL milik pengguna; tidak mengemas data Classicmodels dan Northwind dan tidak dapat berjalan tanpa koneksi. Jalankan hanya `app.py`; jangan menjalankan file di folder `pages/` secara langsung. Folder `pages/` harus berada langsung di sebelah `app.py` (bukan `pages/pages/`).
