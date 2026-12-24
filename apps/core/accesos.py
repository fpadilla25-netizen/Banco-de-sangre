"""Qué módulos ve y qué opciones usa cada usuario, según sus perfiles.

Los perfiles solo deciden a qué entra cada persona. Las reglas del proceso
(vencimientos, bloqueos, compatibilidad) se aplican igual para todos.
"""
from .menu import MODULOS, clave_opcion


def claves_permitidas(usuario):
    """None = todo permitido (superusuario o perfil Administrador). Si no, el conjunto de claves."""
    if usuario is None or not usuario.is_authenticated:
        return set()
    cache = getattr(usuario, "_claves_permitidas", False)
    if cache is not False:
        return cache
    from .models import Perfil

    if usuario.is_superuser:
        claves = None
    else:
        perfiles = list(Perfil.objects.filter(user=usuario))
        if any(p.tipo_funcional == Perfil.TipoFuncional.ADMINISTRADOR for p in perfiles):
            claves = None
        else:
            claves = set()
            for p in perfiles:
                claves.update(p.accesos or [])
    usuario._claves_permitidas = claves
    return claves


def puede_modulo(usuario, clave_modulo):
    if clave_modulo == "inicio":
        return usuario is not None and usuario.is_authenticated
    claves = claves_permitidas(usuario)
    return claves is None or clave_modulo in claves


def puede_opcion(usuario, modulo, sub):
    if not puede_modulo(usuario, modulo["clave"]):
        return False
    claves = claves_permitidas(usuario)
    return claves is None or clave_opcion(modulo, sub) in claves


def modulo_por_clave(clave):
    return next((m for m in MODULOS if m["clave"] == clave), None)


def exige_opcion(clave_modulo, titulo_opcion):
    """Decorador: la vista solo se abre si el perfil del usuario ve esa opción (si no, 404)."""
    from functools import wraps

    from django.contrib.auth.decorators import login_required
    from django.http import Http404

    def decorador(vista):
        @login_required
        @wraps(vista)
        def envoltura(request, *args, **kwargs):
            modulo = modulo_por_clave(clave_modulo)
            sub = next((x for x in modulo["sub"] if x["titulo"] == titulo_opcion), None) if modulo else None
            if sub is None or not puede_opcion(request.user, modulo, sub):
                raise Http404
            return vista(request, *args, **kwargs)
        return envoltura
    return decorador
