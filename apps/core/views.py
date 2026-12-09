from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import render

from apps.auditoria.models import RegistroAuditoria

from .menu import MODULOS


@login_required
def inicio(request):
    recientes = RegistroAuditoria.objects.para_usuario(request.user)[:8]
    return render(request, "core/inicio.html", {"modulo": "inicio", "recientes": recientes})


@login_required
def submenu(request, modulo, indice):
    """Muestra los procesos de un submenú, en orden, mientras se construye."""
    m = next((x for x in MODULOS if x["clave"] == modulo), None)
    if m is None or indice >= len(m["sub"]):
        raise Http404
    sub = m["sub"][indice]
    return render(request, "core/submenu.html", {"modulo": modulo, "titulo_modulo": m["titulo"], "sub": sub})
