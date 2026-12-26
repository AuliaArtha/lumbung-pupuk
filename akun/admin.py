from django.contrib import admin

from .models import Profil


@admin.register(Profil)
class ProfilAdmin(admin.ModelAdmin):
    list_display = ["user", "kota", "bio"]
    search_fields = ["user__username", "kota"]
    list_select_related = ["user"]
