from django.urls import reverse

from .menu import MODULOS


def _url_sub(modulo, indice, sub):
    return reverse(sub["url"]) if sub.get("url") else reverse("submenu", args=[modulo["clave"], indice])


def menu(request):
    from apps.configuracion.permisos import es_administrador

    admin = es_administrador(request.user) if hasattr(request, "user") else False
    modulos = []
    for m in MODULOS:
        if m["clave"] == "admin" and not admin:
            continue
        sub = [{"titulo": x["titulo"], "url": _url_sub(m, i, x)} for i, x in enumerate(m["sub"])]
        url = reverse(m["url"]) if m.get("url") else (sub[0]["url"] if sub else "#")
        modulos.append({"clave": m["clave"], "titulo": m["titulo"], "url": url, "sub": sub})
    return {"modulos_menu": modulos}
