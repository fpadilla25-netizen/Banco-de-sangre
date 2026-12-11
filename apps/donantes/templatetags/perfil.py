"""Filtros para la pantalla de perfil del donante."""
from django import template

register = template.Library()


@register.filter
def solo_digitos(valor):
    return "".join(c for c in str(valor or "") if c.isdigit())
