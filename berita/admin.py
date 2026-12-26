from django.contrib import admin
from django.utils.html import format_html

from .models import Berita, Kategori


@admin.register(Kategori)
class KategoriAdmin(admin.ModelAdmin):
    list_display = ["nama", "slug", "jumlah_berita"]
    search_fields = ["nama"]
    prepopulated_fields = {"slug": ["nama"]}

    @admin.display(description="jumlah berita")
    def jumlah_berita(self, obj):
        return obj.berita.count()


@admin.register(Berita)
class BeritaAdmin(admin.ModelAdmin):
    list_display = ["pratinjau", "judul", "kategori", "penulis", "unggulan", "dibuat"]
    list_display_links = ["judul"]
    list_filter = ["kategori", "unggulan", "dibuat"]
    list_editable = ["unggulan"]
    search_fields = ["judul", "ringkasan", "isi"]
    prepopulated_fields = {"slug": ["judul"]}
    date_hierarchy = "dibuat"
    list_select_related = ["kategori", "penulis"]

    @admin.display(description="gambar")
    def pratinjau(self, obj):
        if not obj.gambar:
            return "-"
        return format_html('<img src="{}" alt="" width="70">', obj.gambar.url)
