from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import redirect, render

from .menu import MODULOS
from .models import PanelUsuario
from .panel import WIDGETS, armar, por_defecto


@login_required
def inicio(request):
    tarjetas = armar(request.user, PanelUsuario.claves_de(request.user))
    return render(request, "core/inicio.html", {"modulo": "inicio", "tarjetas": tarjetas})


@login_required
def personalizar(request):
    if request.method == "POST":
        if "restablecer" in request.POST:
            PanelUsuario.objects.filter(usuario=request.user).delete()
            messages.success(request, "Volviste al panel por defecto de tu centro.")
            return redirect("inicio")
        elegidos = [c for c in request.POST.getlist("widget") if c in WIDGETS]
        orden = {c: int(request.POST.get(f"orden_{c}") or 99) for c in elegidos}
        elegidos.sort(key=lambda c: orden[c])
        panel, _ = PanelUsuario.objects.get_or_create(usuario=request.user)
        panel.widgets = elegidos
        panel.save()
        messages.success(request, "Panel guardado. El cambio quedó registrado en la auditoría.")
        return redirect("inicio")
    actuales = PanelUsuario.claves_de(request.user)
    opciones = []
    for clave, w in WIDGETS.items():
        opciones.append({
            "clave": clave, "titulo": w["titulo"], "proceso": w["proceso"], "etapa": w["etapa"],
            "elegido": clave in actuales, "orden": actuales.index(clave) + 1 if clave in actuales else "",
        })
    opciones.sort(key=lambda o: (not o["elegido"], o["orden"] or 99, o["proceso"]))
    return render(request, "core/personalizar.html", {"modulo": "inicio", "opciones": opciones, "por_defecto": por_defecto(request.user)})


@login_required
def submenu(request, modulo, indice):
    """Muestra un submenú mientras se construye: su vista previa (si tiene) y sus procesos, en orden."""
    m = next((x for x in MODULOS if x["clave"] == modulo), None)
    if m is None or indice >= len(m["sub"]):
        raise Http404
    sub = m["sub"][indice]
    from .context_processors import _habilitado

    from .accesos import puede_opcion

    if not _habilitado(request, sub.get("requiere")) or not puede_opcion(request.user, m, sub):
        raise Http404
    return render(request, "core/submenu.html", {"modulo": modulo, "titulo_modulo": m["titulo"], "sub": sub})
