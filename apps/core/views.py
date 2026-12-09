from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from apps.auditoria.models import RegistroAuditoria

from .menu import MODULOS


@login_required
def inicio(request):
    recientes = RegistroAuditoria.objects.para_usuario(request.user)[:8]
    return render(request, "core/inicio.html", {"modulo": "inicio", "recientes": recientes})


@login_required
def en_construccion(request, modulo):
    titulo = next((m["titulo"] for m in MODULOS if m["clave"] == modulo), modulo)
    return render(request, "core/en_construccion.html", {"modulo": modulo, "titulo": titulo})
