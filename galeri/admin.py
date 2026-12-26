from django.contrib import admin
from django.utils.html import format_html

from .models import Foto


@admin.register(Foto)
class FotoAdmin(admin.ModelAdmin):
    list_display = ["pratinjau", "judul", "pengunggah", "dibuat"]
    list_display_links = ["judul"]
    list_filter = ["dibuat", "pengunggah"]
    search_fields = ["judul", "keterangan"]

    @admin.display(description="gambar")
    def pratinjau(self, obj):
        return format_html('<img src="{}" alt="" width="70">', obj.gambar.url)
