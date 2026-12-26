from django import template

from core.utils import boleh_kelola

register = template.Library()


@register.filter
def bisa_dikelola(objek, user):
    """{% if berita|bisa_dikelola:user %}"""
    return boleh_kelola(user, objek.pemilik)


@register.simple_tag(takes_context=True)
def url_halaman(context, nomor):
    """Tautan pagination yang tetap membawa parameter pencarian/filter."""
    params = context["request"].GET.copy()
    params["page"] = nomor
    return "?" + params.urlencode()
