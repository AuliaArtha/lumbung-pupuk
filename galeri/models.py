from django.conf import settings
from django.db import models

from core.utils import validasi_ukuran_gambar


class Foto(models.Model):
    judul = models.CharField(max_length=120)
    keterangan = models.CharField(max_length=250, blank=True)
    gambar = models.ImageField(upload_to="galeri/%Y/%m/", validators=[validasi_ukuran_gambar])
    pengunggah = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="foto")
    dibuat = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-dibuat", "-pk"]
        verbose_name_plural = "foto"

    def __str__(self):
        return self.judul

    @property
    def pemilik(self):
        return self.pengunggah
