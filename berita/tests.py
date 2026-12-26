import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from galeri.models import Foto
from katalog.models import JenisPupuk, Pupuk
from kontak.models import Pesan

from .models import Berita, Kategori

MEDIA_SEMENTARA = tempfile.mkdtemp()
GIF = (b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04\x00\x00\x00\x00\x00"
       b",\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;")


@override_settings(MEDIA_ROOT=MEDIA_SEMENTARA)
class WebsiteTest(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(MEDIA_SEMENTARA, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.pemilik = User.objects.create_user("pemilik", password="Rahasia#123")
        self.lain = User.objects.create_user("lain", password="Rahasia#123")
        self.staf = User.objects.create_user("staf", password="Rahasia#123", is_staff=True)
        self.kategori = Kategori.objects.create(nama="Daur Ulang")
        self.berita = Berita.objects.create(
            judul="Bank sampah dibuka", kategori=self.kategori, penulis=self.pemilik,
            ringkasan="Ringkasan", isi="Isi berita yang cukup panjang. " * 3)

    def data(self, **ubah):
        return {"judul": "Judul berita baru", "kategori": self.kategori.pk,
                "ringkasan": "Ringkas", "isi": "Kalimat isi berita. " * 5, **ubah}

    def test_halaman_publik(self):
        for url in [reverse("core:beranda"), reverse("core:tentang"), reverse("berita:daftar"),
                    reverse("katalog:daftar"), reverse("katalog:cari"), reverse("galeri:daftar"), reverse("kontak:kontak"),
                    reverse("akun:login"), reverse("akun:registrasi"), self.berita.get_absolute_url()]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_tamu_diarahkan_ke_login(self):
        for url in [reverse("berita:tambah"), reverse("berita:ubah", args=[self.berita.slug]),
                    reverse("berita:hapus", args=[self.berita.slug]), reverse("galeri:tambah"),
                    reverse("akun:dashboard")]:
            respons = self.client.get(url)
            self.assertEqual(respons.status_code, 302, url)
            self.assertIn(reverse("akun:login"), respons.url)

    def test_crud_berita(self):
        self.client.force_login(self.pemilik)
        self.client.post(reverse("berita:tambah"), self.data(unggulan="on"))
        baru = Berita.objects.get(judul="Judul berita baru")
        self.assertEqual(baru.penulis, self.pemilik)
        self.assertFalse(baru.unggulan, "anggota biasa tidak boleh membuat unggulan")
        self.client.post(reverse("berita:ubah", args=[baru.slug]), self.data(judul="Judul sudah diubah"))
        baru.refresh_from_db()
        self.assertEqual(baru.judul, "Judul sudah diubah")
        url_hapus = reverse("berita:hapus", args=[baru.slug])
        self.client.get(url_hapus)  # GET hanya menampilkan konfirmasi
        self.assertTrue(Berita.objects.filter(pk=baru.pk).exists())
        self.client.post(url_hapus)
        self.assertFalse(Berita.objects.filter(pk=baru.pk).exists())

    def test_hak_akses_pemilik(self):
        self.client.force_login(self.lain)
        for nama in ["berita:ubah", "berita:hapus"]:
            self.assertEqual(self.client.post(reverse(nama, args=[self.berita.slug])).status_code, 403)
        self.client.force_login(self.staf)
        self.assertEqual(self.client.get(reverse("berita:ubah", args=[self.berita.slug])).status_code, 200)

    def test_validasi_dan_slug(self):
        self.client.force_login(self.pemilik)
        self.client.post(reverse("berita:tambah"), self.data(judul="pendek", isi="pendek"))
        self.assertEqual(Berita.objects.count(), 1)
        self.client.post(reverse("berita:tambah"), self.data(judul=self.berita.judul))
        self.assertEqual(Berita.objects.count(), 2)
        self.assertEqual(Berita.objects.values("slug").distinct().count(), 2)

    def data_pupuk(self, **ubah):
        jenis, _ = JenisPupuk.objects.get_or_create(nama="Organik")
        return {"nama": "Kompos uji", "jenis": jenis.pk, "kandungan": "Bahan organik", "berat": 25,
                "harga": 30000, "deskripsi": "Keterangan produk yang cukup panjang.",
                "cara_pakai": "Campur dengan tanah.", **ubah}

    def test_crud_pupuk_dan_hak_akses(self):
        self.assertIn(reverse("akun:login"), self.client.get(reverse("katalog:tambah")).url)
        self.client.force_login(self.pemilik)
        self.client.post(reverse("katalog:tambah"), self.data_pupuk(harga=5))
        self.assertFalse(Pupuk.objects.exists(), "harga terlalu kecil harus ditolak")
        self.client.post(reverse("katalog:tambah"), self.data_pupuk())
        pupuk = Pupuk.objects.get()
        self.assertEqual(pupuk.penambah, self.pemilik)
        self.assertEqual(pupuk.harga_rupiah, "Rp30.000")
        self.client.post(reverse("katalog:ubah", args=[pupuk.slug]), self.data_pupuk(harga=35000))
        pupuk.refresh_from_db()
        self.assertEqual(pupuk.harga, 35000)
        self.client.force_login(self.lain)
        for nama in ["katalog:ubah", "katalog:hapus"]:
            self.assertEqual(self.client.post(reverse(nama, args=[pupuk.slug])).status_code, 403)
        self.client.force_login(self.pemilik)
        self.client.post(reverse("katalog:hapus", args=[pupuk.slug]))
        self.assertFalse(Pupuk.objects.exists())

    def test_pencarian_dan_pagination(self):
        data = self.data_pupuk()
        data["jenis"] = JenisPupuk.objects.get(pk=data["jenis"])
        for i in range(8):
            Pupuk.objects.create(**{**data, "nama": f"Kompos {i}"}, penambah=self.pemilik)
        respons = self.client.get(reverse("katalog:cari"), {"q": "kompos"})
        self.assertEqual(respons.context["jumlah"], 8)
        self.assertContains(respons, "?q=kompos&amp;page=2")
        self.assertContains(self.client.get(reverse("katalog:cari"), {"q": "zzzz"}), "Data tidak ditemukan")

    def test_galeri_unggah_dan_hapus(self):
        self.client.force_login(self.pemilik)
        gambar = SimpleUploadedFile("a.gif", GIF, content_type="image/gif")
        self.client.post(reverse("galeri:tambah"), {"judul": "Foto uji", "gambar": gambar})
        foto = Foto.objects.get()
        self.client.force_login(self.lain)
        self.assertEqual(self.client.post(reverse("galeri:hapus", args=[foto.pk])).status_code, 403)
        self.client.force_login(self.pemilik)
        self.client.post(reverse("galeri:hapus", args=[foto.pk]))
        self.assertFalse(Foto.objects.exists())

    def test_kontak_tersimpan(self):
        self.client.post(reverse("kontak:kontak"), {
            "nama": "Tamu", "email": "tamu@example.com", "subjek": "Halo", "isi": "Pesan untuk pengelola."})
        self.assertEqual(Pesan.objects.count(), 1)

    def test_registrasi_login_logout(self):
        respons = self.client.post(reverse("akun:registrasi"), {
            "username": "baru", "email": "baru@example.com",
            "password1": "Sandi-Kuat-2026", "password2": "Sandi-Kuat-2026"}, follow=True)
        self.assertContains(respons, "Akun berhasil dibuat.")
        self.assertTrue(User.objects.get(username="baru").profil)
        self.client.post(reverse("akun:logout"))
        gagal = self.client.post(reverse("akun:login"), {"username": "baru", "password": "salah"})
        self.assertContains(gagal, "Gagal masuk")
