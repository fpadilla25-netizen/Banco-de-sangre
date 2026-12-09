from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render

from .models import RegistroAuditoria


@login_required
def lista(request):
    registros = RegistroAuditoria.objects.para_usuario(request.user).select_related("entidad")
    f = request.GET
    if f.get("usuario"):
        registros = registros.filter(usuario_texto__icontains=f["usuario"])
    if f.get("accion"):
        registros = registros.filter(accion=f["accion"])
    if f.get("desde"):
        registros = registros.filter(fecha__date__gte=f["desde"])
    if f.get("hasta"):
        registros = registros.filter(fecha__date__lte=f["hasta"])
    pagina = Paginator(registros, 25).get_page(f.get("pagina"))
    contexto = {"modulo": "admin", "pagina": pagina, "acciones": RegistroAuditoria.Accion.choices, "f": f}
    plantilla = "auditoria/_tabla.html" if request.htmx else "auditoria/lista.html"
    return render(request, plantilla, contexto)
