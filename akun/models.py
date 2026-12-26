from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

from core.utils import validasi_ukuran_gambar


class Profil(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profil")
    bio = models.CharField(max_length=250, blank=True)
    kota = models.CharField(max_length=80, blank=True)
    foto = models.ImageField(upload_to="profil/", blank=True, validators=[validasi_ukuran_gambar])

    class Meta:
        verbose_name_plural = "profil"

    def __str__(self):
        return f"Profil {self.user.username}"


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def buat_profil(sender, instance, created, raw=False, **kwargs):
    """Setiap akun baru otomatis mendapat profil."""
    if created and not raw:
        Profil.objects.get_or_create(user=instance)
