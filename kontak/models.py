from django.core.validators import MinLengthValidator
from django.db import models


class Pesan(models.Model):
    nama = models.CharField(max_length=100)
    email = models.EmailField()
    subjek = models.CharField(max_length=150)
    isi = models.TextField("pesan", validators=[MinLengthValidator(10)])
    dibaca = models.BooleanField("sudah dibaca", default=False)
    dikirim = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-dikirim"]
        verbose_name = "pesan kontak"
        verbose_name_plural = "pesan kontak"

    def __str__(self):
        return f"{self.subjek} - {self.nama}"
