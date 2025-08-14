# 🚀 FastAPI Backend Project (Windows)
Panduan lengkap menjalankan proyek ini di laptop Windows Anda.  
Disusun agar pengguna **yang baru pertama kali menggunakan FastAPI** dapat mengikuti langkah demi langkah sampai API berjalan.

---

## 📌 Tentang Proyek
Proyek ini adalah REST API Backend berbasis [FastAPI](https://fastapi.tiangolo.com/) yang memiliki fitur:

1. **Authentication**  
   - Registrasi & login menggunakan JWT token.
   - Proteksi route sehingga hanya user yang sudah login yang bisa mengaksesnya.

2. **User Management**  
   - CRUD (Create, Read, Update, Delete) untuk data user.
   - Username & email harus unik.

3. **Content Management**  
   - CRUD untuk konten/artikel yang dimiliki user.
   - Hanya pemilik konten yang bisa mengedit/menghapus kontennya.

4. **Database PostgreSQL**  
   - Menyimpan data user & konten.
   - Migrasi database dikelola dengan Alembic.

5. **Unit Tests**  
   - Menggunakan `pytest` untuk menguji fitur utama.

---

## 📊 Ringkasan Endpoint API

| Endpoint              | Method | Deskripsi |
|-----------------------|--------|-----------|
| **/users/**           | POST   | Registrasi user baru |
| **/token**            | POST   | Login dan mendapatkan JWT token |
| **/users/{id}**       | GET    | Ambil data user berdasarkan ID |
| **/users/{id}**       | PUT    | Update data user |
| **/users/{id}**       | DELETE | Hapus user |
| **/content/**         | POST   | Buat konten baru |
| **/content/**         | GET    | Ambil semua konten milik user |
| **/content/{id}**     | GET    | Ambil konten berdasarkan ID |
| **/content/{id}**     | PUT    | Update konten |
| **/content/{id}**     | DELETE | Hapus konten |

---

## 1️⃣ Persiapan Tools
Pastikan laptop Windows Anda sudah memiliki:

1. **Python 3.9+** → [Download](https://www.python.org/downloads/)  
2. **Git** → [Download](https://git-scm.com/download/win)  
3. **PostgreSQL** → [Download](https://www.postgresql.org/download/windows/)

> ⚠️ Saat instal PostgreSQL, catat:
> - **Username** (default: `postgres`)
> - **Password** (misal: `heninurul`)
> - **Port** (default: `5432`)

---

## 2️⃣ Membuat Database PostgreSQL

### Langkah:
1. Buka **SQL Shell (psql)** atau **pgAdmin**.
2. Login menggunakan username & password PostgreSQL Anda.
3. Buat database kosong:
```sql
CREATE DATABASE fastapi_db;
```
4. Jangan buat tabel manual, tabel akan dibuat otomatis oleh Alembic saat migrasi.

---

## 3️⃣ Struktur Tabel

Setelah migrasi (`alembic upgrade head`), dua tabel akan terbentuk:

### **Tabel `users`**
```sql
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### **Tabel `content`**
```sql
CREATE TABLE IF NOT EXISTS content (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    body TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);
```

**Relasi:**  
1 user → banyak konten (One-to-Many).  
Jika user dihapus, semua kontennya ikut terhapus (`ON DELETE CASCADE`).

---

## 4️⃣ Mengunduh Proyek dari GitHub
```bash
git clone <URL_REPOSITORY_GITHUB>
cd <NAMA_FOLDER_PROJECT>
```

---

## 5️⃣ Membuat Virtual Environment
```bash
python -m venv venv
```

---

## 6️⃣ Mengaktifkan Virtual Environment
```bash
venv\Scripts\activate
```

---

## 7️⃣ Menginstal Dependensi
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 8️⃣ Membuat File baru di project dengan nama -- >  .env

DATABASE_URL=postgresql://USERNAME_DB:PASSWORD_DB@localhost:5432/NAMA_DATABASE
SECRET_KEY=ubah_dengan_string_rahasia_panjang
ACCESS_TOKEN_EXPIRE_MINUTES=30


Contoh dalam program ini:

DATABASE_URL=postgresql://postgres:heninurul@localhost:5432/fastapi_db
SECRET_KEY=rahasia_super_aman_123456
ACCESS_TOKEN_EXPIRE_MINUTES=30


> ⚠️ Sesuaikan `USERNAME_DB`, `PASSWORD_DB`, dan `NAMA_DATABASE` dengan pengaturan PostgreSQL Anda.

---

## 9️⃣ Migrasi Database
# 1. Pastikan Alembic ter-install
```bash
pip install alembic

# 3. Jalankan migrasi ke versi terbaru
```bash
alembic upgrade head
```

---

## 🔟 Menjalankan Server
```bash
uvicorn app.main:app --reload
```
Akses API di:
- Swagger UI → [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- ReDoc → [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 📐 Validasi Data (Pydantic)
Menggunakan **Pydantic** untuk memastikan data masuk sesuai format.
Pydantic akan secara otomatis memeriksa tipe data dan memberikan error detail jika format tidak sesuai.

---

## 🧪 Menjalankan Pengujian
Jalankan semua test:
```bash
pytest -v
```
hasil jika berhasil
tests/test_edge_cases.py::test_invalid_login PASSED                                                       [  7%]
tests/test_edge_cases.py::test_invalid_jwt PASSED                                                         [ 15%]
tests/test_edge_cases.py::test_user_not_found PASSED                                                      [ 23%]
tests/test_edge_cases.py::test_unauthorized_access_to_content PASSED                                      [ 30%]
tests/test_main.py::test_login_success PASSED                                                             [ 38%]
tests/test_main.py::test_login_failed PASSED                                                              [ 46%]
tests/test_main.py::test_get_user_detail PASSED                                                           [ 53%]
tests/test_main.py::test_update_user PASSED                                                               [ 61%]
tests/test_main.py::test_create_content PASSED                                                            [ 69%]
tests/test_main.py::test_list_content PASSED                                                              [ 76%]
tests/test_main.py::test_update_content PASSED                                                            [ 84%]
tests/test_main.py::test_delete_content PASSED                                                            [ 92%]
tests/test_main.py::test_database_interaction PASSED                                                      [100%]

### Struktur Test
#### **tests/test_main.py**
- **POST /users/** → Registrasi user baru
- **POST /token** → Login & JWT token
- **GET /users/{id}** → Ambil user by ID
- **PUT /users/{id}** → Update user
- **DELETE /users/{id}** → Hapus user
- **POST /content/** → Buat konten
- **GET /content/** → Ambil semua konten
- **GET /content/{id}** → Ambil konten by ID
- **PUT /content/{id}** → Update konten
- **DELETE /content/{id}** → Hapus konten

#### **tests/test_edge_cases.py**
- Akses endpoint tanpa token JWT
- Login dengan data salah
- Registrasi user duplikat
- Update/hapus konten milik user lain
- Input data tidak valid

---

## 📂 Struktur Folder
```
app/
 ├── init.py
 ├── main.py        # Entry point FastAPI
 ├── database.py    # Koneksi ke PostgreSQL
 ├── models.py      # ORM models (SQLAlchemy)
 ├── schemas.py     # Pydantic schemas untuk validasi data
 ├── crud.py        # Query database (Create, Read, Update, Delete)
 ├── auth.py        # JWT authentication & login logic
 ├── routers/       # Folder endpoint (routing API)
 │   ├── user.py        # Endpoint untuk user (CRUD)
 │   ├── content.py     # Endpoint untuk konten (CRUD)
 │   └── auth.py        # Endpoint login & JWT token
migrations/         # Folder migrasi database Alembic
 ├── versions/      # File migrasi versi database
 └── env.py
scripts/            # Script tambahan
 ├── hash_existing_users.py     # Hash password user lama
 └── seed_users_and_content.py  # Seeder data awal
tests/              # Folder unit test
 ├── test_main.py           # Test endpoint utama (happy path)
 └── test_edge_cases.py     # Test kasus error & edge case
alembic.ini         # Konfigurasi Alembic
requirements.txt    # Daftar dependensi Python
.env                # File konfigurasi environment


---


