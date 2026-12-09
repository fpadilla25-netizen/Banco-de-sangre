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
