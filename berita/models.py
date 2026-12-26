from django.conf import settings
from django.core.validators import MinLengthValidator
from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from core.utils import validasi_ukuran_gambar


def slug_unik(model, teks, pk=None, panjang=200):
    """Membuat slug yang belum dipakai: judul, judul-2, judul-3, dst."""
    dasar = slugify(teks)[:panjang] or "konten"
    slug, nomor = dasar, 2
    # "tambah" adalah alamat form, jadi tidak boleh dipakai sebagai slug.
    while slug == "tambah" or model.objects.filter(slug=slug).exclude(pk=pk).exists():
        slug = f"{dasar}-{nomor}"
        nomor += 1
    return slug


class Kategori(models.Model):
    nama = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(max_length=80, unique=True, blank=True)
    deskripsi = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["nama"]
        verbose_name_plural = "kategori"

    def __str__(self):
        return self.nama

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slug_unik(Kategori, self.nama, self.pk, 70)
        super().save(*args, **kwargs)


class Berita(models.Model):
    judul = models.CharField(max_length=200, validators=[MinLengthValidator(10)])
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    kategori = models.ForeignKey(Kategori, on_delete=models.PROTECT, related_name="berita")
    penulis = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="berita")
    ringkasan = models.CharField(max_length=250, help_text="Satu atau dua kalimat pembuka.")
    isi = models.TextField(validators=[MinLengthValidator(50)])
    gambar = models.ImageField(upload_to="berita/%Y/%m/", blank=True, validators=[validasi_ukuran_gambar])
    unggulan = models.BooleanField("tampilkan sebagai unggulan", default=False)
    dibuat = models.DateTimeField(auto_now_add=True)
    diperbarui = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-dibuat", "-pk"]
        verbose_name_plural = "berita"

    def __str__(self):
        return self.judul

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slug_unik(Berita, self.judul, self.pk)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("berita:detail", args=[self.slug])

    @property
    def pemilik(self):
        return self.penulis
