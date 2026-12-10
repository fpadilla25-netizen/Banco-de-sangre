from django.urls import reverse

from .menu import MODULOS


def _url_sub(modulo, indice, sub):
    return reverse(sub["url"]) if sub.get("url") else reverse("submenu", args=[modulo["clave"], indice])


def _activo(request, url):
    ruta = getattr(request, "path", "")
    return ruta == url or (url.count("/") > 2 and not url.startswith("/modulo/") and ruta.startswith(url))


def _habilitado(request, clave):
    if not clave:
        return True
    usuario = getattr(request, "user", None)
    if usuario is None or not usuario.is_authenticated:
        return False
    if usuario.is_superuser and not usuario.entidad_id:
        return True
    from apps.configuracion.models import Parametro

    return bool(Parametro.obtener(usuario.entidad, clave))


def menu(request):
    from apps.configuracion.permisos import es_administrador

    admin = es_administrador(request.user) if hasattr(request, "user") else False
    modulos = []
    from .accesos import puede_modulo, puede_opcion

    usuario = getattr(request, "user", None)
    for m in MODULOS:
        if m["clave"] == "admin":
            if not admin:
                continue
        elif not puede_modulo(usuario, m["clave"]):
            continue
        sub = [
            {"titulo": x["titulo"], "url": _url_sub(m, i, x), "activo": _activo(request, _url_sub(m, i, x))}
            for i, x in enumerate(m["sub"])
            if _habilitado(request, x.get("requiere")) and (m["clave"] == "admin" or puede_opcion(usuario, m, x))
        ]
        if m["clave"] not in ("inicio", "admin") and not sub:
            continue
        url = reverse(m["url"]) if m.get("url") else (sub[0]["url"] if sub else "#")
        modulos.append({"clave": m["clave"], "titulo": m["titulo"], "url": url, "sub": sub})
    return {"modulos_menu": modulos}
