from django.contrib import admin

from .models import Pesan


@admin.register(Pesan)
class PesanAdmin(admin.ModelAdmin):
    list_display = ["subjek", "nama", "email", "dikirim", "dibaca"]
    list_filter = ["dibaca", "dikirim"]
    search_fields = ["nama", "email", "subjek", "isi"]
    readonly_fields = ["nama", "email", "subjek", "isi", "dikirim"]
    actions = ["tandai_dibaca"]

    @admin.action(description="Tandai sudah dibaca")
    def tandai_dibaca(self, request, queryset):
        queryset.update(dibaca=True)

    def has_add_permission(self, request):
        return False  # pesan hanya masuk lewat form kontak
