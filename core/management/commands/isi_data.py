"""Mengisi database dengan data contoh: python manage.py isi_data"""
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import User
from django.core.files import File
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.utils.crypto import get_random_string

from berita.models import Berita, Kategori
from galeri.models import Foto
from katalog.models import JenisPupuk, Pupuk

KEMASAN = "Simpan di tempat kering dan tertutup, jauh dari jangkauan anak-anak."
ANJURAN = "Takaran bergantung pada tanaman dan kondisi tanah. Ikuti petunjuk pada kemasan atau tanyakan ke penyuluh pertanian."

# (nama, jenis, gambar, kandungan, berat, harga contoh, tersedia, keterangan, cara pakai)
PUPUK = [
    ("Urea", "Tunggal", "urea", "Nitrogen (N) 46%", 50, 350000, True,
     "Pupuk sumber nitrogen untuk mendukung pertumbuhan daun dan batang.", "Tabur di sekitar tanaman saat tanah lembap, lalu tutup tipis dengan tanah."),
    ("NPK 15-15-15", "Majemuk", "npk", "N 15%, P2O5 15%, K2O 15%", 50, 620000, True,
     "Pupuk majemuk berisi tiga unsur utama dengan perbandingan seimbang.", "Berikan dengan cara ditabur atau ditugal di dekat perakaran."),
    ("SP-36", "Tunggal", "sp36", "Fosfat (P2O5) 36%", 50, 300000, True,
     "Sumber fosfat yang berperan dalam pertumbuhan akar.", "Umumnya diberikan sebagai pupuk dasar saat pengolahan tanah."),
    ("KCl", "Tunggal", "kcl", "Kalium (K2O) 60%", 50, 520000, False,
     "Sumber kalium untuk membantu pengisian buah dan biji.", "Tabur merata di sekitar tanaman sesuai tahap pertumbuhan."),
    ("ZA", "Tunggal", "za", "N 21%, Sulfur 24%", 50, 280000, True,
     "Pupuk yang menyediakan nitrogen sekaligus belerang.", "Tabur di dekat tanaman dan jangan menempel pada daun."),
    ("Kompos Matang", "Organik", "kompos", "Bahan organik dari sisa tanaman", 25, 30000, True,
     "Kompos untuk menambah bahan organik dan memperbaiki struktur tanah.", "Campurkan ke tanah saat menyiapkan bedengan."),
    ("Pupuk Kandang Kambing", "Organik", "kandang", "Kotoran kambing yang sudah difermentasi", 25, 25000, True,
     "Pupuk kandang yang sudah difermentasi sehingga siap dipakai.", "Campurkan dengan tanah beberapa hari sebelum tanam."),
    ("Dolomit", "Pembenah Tanah", "dolomit", "Kalsium dan magnesium karbonat", 50, 75000, True,
     "Bahan pengapuran untuk membantu menaikkan pH tanah yang masam.", "Sebar merata lalu aduk dengan tanah sebelum tanam. Cek pH tanah lebih dulu."),
]

# (judul, kategori, gambar, ringkasan, isi)
BERITA = [
    ("Membaca Angka pada Kemasan Pupuk NPK", "Pemupukan", "lahan",
     "Tiga angka pada karung menunjukkan persentase unsur hara.",
     "Pada kemasan NPK 15-15-15, angka pertama adalah nitrogen, kedua fosfat, dan ketiga kalium.\n\nArtinya, dalam 100 kg pupuk terdapat sekitar 15 kg dari masing-masing unsur tersebut."),
    ("Cara Menyimpan Pupuk Agar Tidak Menggumpal", "Perawatan", "gudang",
     "Karung sebaiknya tidak diletakkan langsung di lantai.",
     "Alasi karung dengan palet atau papan dan beri jarak dari dinding.\n\nSetelah dibuka, ikat kembali karung dengan rapat karena sebagian pupuk mudah menyerap uap air."),
    ("Mengapa pH Tanah Perlu Dicek", "Tanah", "lahan2",
     "Tanah yang terlalu masam membuat unsur hara sulit diserap.",
     "Pengecekan bisa dilakukan dengan alat ukur pH atau kertas lakmus.\n\nKalau tanah masam, petani biasanya memakai kapur seperti dolomit. Konsultasikan takarannya dengan penyuluh."),
    ("Membuat Kompos dari Jerami Sisa Panen", "Organik", "kompos2",
     "Jerami bisa dikembalikan ke lahan setelah dikomposkan.",
     "Tumpuk jerami berlapis, jaga tetap lembap, lalu balik secara berkala.\n\nKompos yang matang berwarna gelap dan tidak berbau menyengat."),
]

FOTO = [
    ("Gudang pupuk", "Karung disusun di atas palet.", "gudang"),
    ("Sawah", "Lahan padi di sekitar desa.", "lahan"),
    ("Kebun sayur", "Bedengan yang siap ditanami.", "lahan2"),
    ("Tumpukan kompos", "Kompos yang sedang diproses.", "kompos2"),
    ("Urea", "Contoh kemasan urea.", "urea"),
    ("NPK", "Contoh kemasan NPK.", "npk"),
    ("Dolomit", "Contoh kemasan dolomit.", "dolomit"),
    ("Kompos", "Contoh kemasan kompos.", "kompos"),
    ("Pupuk kandang", "Contoh kemasan pupuk kandang.", "kandang"),
    ("ZA", "Contoh kemasan ZA.", "za"),
]


class Command(BaseCommand):
    help = "Mengisi data contoh (pengguna, kategori, berita, foto)."

    def add_arguments(self, parser):
        parser.add_argument("--password", help="Password akun contoh (acak bila dikosongkan).")

    def handle(self, *args, **options):
        if Berita.objects.exists() or Pupuk.objects.exists():
            self.stdout.write("Database sudah berisi data; tidak ada yang ditambahkan.")
            return
        sandi = options["password"] or get_random_string(12)
        penulis = []
        for nama in ["rani", "bagas"]:
            user, baru = User.objects.get_or_create(username=nama, defaults={"email": f"{nama}@example.com"})
            if baru:
                user.set_password(sandi)
                user.save()
                self.stdout.write(f"Akun contoh: {nama} / {sandi}")
            penulis.append(user)

        folder = settings.BASE_DIR / "seed_images"

        for i, (nama, jenis, gambar, kandungan, berat, harga, ada, keterangan, pakai) in enumerate(PUPUK):
            pupuk = Pupuk(
                nama=nama, jenis=JenisPupuk.objects.get_or_create(nama=jenis)[0],
                penambah=penulis[i % 2], kandungan=kandungan, berat=berat, harga=harga,
                tersedia=ada, deskripsi=f"{keterangan} {KEMASAN}", cara_pakai=f"{pakai} {ANJURAN}")
            with open(folder / f"{gambar}.jpg", "rb") as f:
                pupuk.gambar.save(f"{gambar}.jpg", File(f))

        for i, (judul, kat, gambar, ringkasan, isi) in enumerate(BERITA):
            berita = Berita(judul=judul, kategori=Kategori.objects.get_or_create(nama=kat)[0],
                            penulis=penulis[i % 2], ringkasan=ringkasan, isi=isi)
            with open(folder / f"{gambar}.jpg", "rb") as f:
                berita.gambar.save(f"{gambar}.jpg", File(f))
            Berita.objects.filter(pk=berita.pk).update(dibuat=timezone.now() - timedelta(days=i * 3))

        for i, (judul, keterangan, gambar) in enumerate(FOTO):
            foto = Foto(judul=judul, keterangan=keterangan, pengunggah=penulis[i % 2])
            with open(folder / f"{gambar}.jpg", "rb") as f:
                foto.gambar.save(f"{gambar}.jpg", File(f))

        self.stdout.write(self.style.SUCCESS("Data contoh berhasil dibuat."))
