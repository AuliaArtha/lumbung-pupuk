from django.contrib import admin
from django.utils.html import format_html

from .models import JenisPupuk, Pupuk


@admin.register(JenisPupuk)
class JenisPupukAdmin(admin.ModelAdmin):
    list_display = ["nama", "slug"]
    search_fields = ["nama"]
    prepopulated_fields = {"slug": ["nama"]}


@admin.register(Pupuk)
class PupukAdmin(admin.ModelAdmin):
    list_display = ["pratinjau", "nama", "jenis", "harga", "tersedia", "penambah"]
    list_display_links = ["nama"]
    list_editable = ["harga", "tersedia"]
    list_filter = ["jenis", "tersedia"]
    search_fields = ["nama", "kandungan", "deskripsi"]
    prepopulated_fields = {"slug": ["nama"]}
    list_select_related = ["jenis", "penambah"]

    @admin.display(description="gambar")
    def pratinjau(self, obj):
        if not obj.gambar:
            return "-"
        return format_html('<img src="{}" alt="" width="60">', obj.gambar.url)
