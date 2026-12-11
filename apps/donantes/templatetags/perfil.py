"""Resumen del donante para la pantalla de perfil (solo lectura, a partir de su historial)."""
from datetime import timedelta

from django import template
from django.utils import timezone

register = template.Library()


@register.simple_tag
def resumen_donante(historial):
    from apps.donantes.models import Asistencia

    E, C = Asistencia.Estado, Asistencia.Clase
    lista = list(historial)
    hace_un_anio = timezone.now() - timedelta(days=365)
    donadas = [a for a in lista if a.estado in (E.DONADA, E.NO_TERMINADA)]
    recientes = [a for a in donadas if a.llegada >= hace_un_anio]
    return {
        "ofrecimientos": len(lista),
        "donaciones": len(donadas),
        "st": sum(a.clase == C.SANGRE_TOTAL for a in donadas),
        "af": sum(a.clase == C.AFERESIS for a in donadas),
        "recientes": len(recientes),
        "recientes_st": sum(a.clase == C.SANGRE_TOTAL for a in recientes),
        "recientes_af": sum(a.clase == C.AFERESIS for a in recientes),
        "ultima": donadas[0] if donadas else None,
        "rechazos": sum(a.estado == E.RECHAZADA for a in lista),
    }


@register.filter
def solo_digitos(valor):
    return "".join(c for c in str(valor or "") if c.isdigit())
