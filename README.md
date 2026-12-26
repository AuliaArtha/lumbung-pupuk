# Lumbung Pupuk – Katalog Pupuk untuk Petani

Proyek Akhir Pemrograman Web. Django 5.2, SQLite, Django Template, Bootstrap 5 (disimpan lokal).
Nama organisasi, kontak, dan harga dan isi data hanyalah contoh.

## Menjalankan di komputer (butuh Python 3.10+)

```bash
python -m venv venv
venv\Scripts\activate            # Windows
source venv/bin/activate         # macOS/Linux
pip install -r requirements.txt
python manage.py migrate
python manage.py isi_data        # data contoh; CATAT password akun rani dan bagas yang tampil
python manage.py createsuperuser # akun admin
python manage.py runserver
```

Buka http://127.0.0.1:8000/ (admin: /admin/). Tes: `python manage.py test`.

## Struktur

| Folder | Isi |
| --- | --- |
| `config/` | settings, URL utama, WSGI |
| `core/` | beranda, about, fungsi bantu (hak akses, pagination, validasi gambar), perintah `isi_data` |
| `katalog/` | model `JenisPupuk`, `Pupuk`; katalog, detail, pencarian, CRUD |
| `berita/` | model `Kategori`, `Berita`; Info Tani (daftar, detail, CRUD) |
| `galeri/` | model `Foto`; daftar, unggah, ubah, hapus |
| `kontak/` | model `Pesan`; formulir kontak |
| `akun/` | model `Profil`; registrasi, login, logout, dashboard |
| `templates/`, `static/` | tampilan, CSS, JavaScript |
| `seed_images/` | ilustrasi untuk data contoh |

## Database

```
User 1──1 Profil
User 1──N Pupuk  N──1 JenisPupuk
User 1──N Berita N──1 Kategori
User 1──N Foto
Pesan (dikirim pengunjung, tanpa akun)
```

`Kategori` memakai `PROTECT` (kategori yang masih punya berita tidak bisa dihapus).
Bila user dihapus, produk, berita, foto, dan profilnya ikut terhapus (`CASCADE`).

## Alur kerja (MVT)

1. Browser meminta URL. `config/urls.py` meneruskannya ke `urls.py` milik app.
2. View mengambil atau menyimpan data lewat model (Django ORM).
3. View mengirim data ke template; `base.html` menjadi kerangka semua halaman.
4. Form: `POST` + token CSRF → divalidasi ModelForm → disimpan → pesan sukses → redirect.

Contoh menambah produk: `/katalog/tambah/` → `@login_required` → `katalog.views.tambah` →
`PupukForm.is_valid()` → `penambah = request.user` → `save()` (slug dibuat otomatis) → halaman detail.

## Hak akses

| Aksi | Tamu | Anggota | Admin (staff) |
| --- | --- | --- | --- |
| Melihat katalog, info tani, galeri, mencari, mengirim pesan | ✔ | ✔ | ✔ |
| Menambah produk, info, dan foto | – | ✔ | ✔ |
| Mengubah/menghapus | – | milik sendiri | semua |
| Menandai berita unggulan | – | – | ✔ |
| Panel `/admin/` | – | – | ✔ (sesuai izin; superuser penuh) |

Jenis pupuk dan kategori dikelola lewat panel admin.

## Deploy ke PythonAnywhere

Ganti `USERNAME` dengan nama akun Anda. Menu di PythonAnywhere dapat berubah sewaktu-waktu.

1. Buka **Consoles → Bash**:
   ```bash
   git clone https://github.com/AKUN-GITHUB/NAMA-REPO.git lumbung-pupuk
   cd lumbung-pupuk
   python3.13 -m venv venv && source venv/bin/activate   # atau versi Python yang tersedia (3.10+)
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py isi_data
   python manage.py createsuperuser
   python manage.py collectstatic
   ```
2. **Web → Add a new web app → Manual configuration**, pilih versi Python yang sama.
3. **Virtualenv:** `/home/USERNAME/lumbung-pupuk/venv`
4. **WSGI configuration file**, ganti seluruh isinya:
   ```python
   import os, sys
   sys.path.insert(0, "/home/USERNAME/lumbung-pupuk")
   os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"
   os.environ["DJANGO_DEBUG"] = "False"
   os.environ["DJANGO_SECRET_KEY"] = "ISI-DENGAN-TEKS-ACAK-PANJANG"
   os.environ["DJANGO_ALLOWED_HOSTS"] = "USERNAME.pythonanywhere.com"
   from django.core.wsgi import get_wsgi_application
   application = get_wsgi_application()
   ```
5. **Static files:** `/static/` → `/home/USERNAME/lumbung-pupuk/staticfiles`,
   `/media/` → `/home/USERNAME/lumbung-pupuk/media`
6. Klik **Reload**.

Jangan menulis password atau `SECRET_KEY` server ke GitHub.
