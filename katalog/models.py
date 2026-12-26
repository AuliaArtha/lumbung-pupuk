from django.conf import settings
from django.core.validators import MinLengthValidator, MinValueValidator
from django.db import models
from django.urls import reverse

from berita.models import slug_unik
from core.utils import validasi_ukuran_gambar


class JenisPupuk(models.Model):
    nama = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(max_length=80, unique=True, blank=True)

    class Meta:
        ordering = ["nama"]
        verbose_name = "jenis pupuk"
        verbose_name_plural = "jenis pupuk"

    def __str__(self):
        return self.nama

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slug_unik(JenisPupuk, self.nama, self.pk, 70)
        super().save(*args, **kwargs)


class Pupuk(models.Model):
    nama = models.CharField(max_length=120, validators=[MinLengthValidator(3)])
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    jenis = models.ForeignKey(JenisPupuk, on_delete=models.PROTECT, related_name="produk")
    penambah = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="pupuk")
    kandungan = models.CharField(max_length=120)
    berat = models.PositiveIntegerField("berat kemasan (kg)", validators=[MinValueValidator(1)])
    harga = models.PositiveIntegerField("harga per kemasan (Rp)", validators=[MinValueValidator(1000)])
    tersedia = models.BooleanField("stok tersedia", default=True)
    deskripsi = models.TextField(validators=[MinLengthValidator(30)])
    cara_pakai = models.TextField("cara pakai")
    gambar = models.ImageField(upload_to="pupuk/%Y/%m/", blank=True, validators=[validasi_ukuran_gambar])
    dibuat = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-dibuat", "-pk"]
        verbose_name_plural = "pupuk"

    def __str__(self):
        return self.nama

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slug_unik(Pupuk, self.nama, self.pk, 120)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("katalog:detail", args=[self.slug])

    @property
    def pemilik(self):
        return self.penambah

    @property
    def harga_rupiah(self):
        return "Rp" + f"{self.harga:,}".replace(",", ".")
