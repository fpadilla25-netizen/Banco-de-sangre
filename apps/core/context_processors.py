from django.urls import reverse

from .menu import MODULOS


def menu(request):
    modulos = []
    for m in MODULOS:
        sub = []
        for s in m["sub"]:
            if isinstance(s, dict):
                sub.append({"titulo": s["titulo"], "url": reverse(s["url"])})
            else:
                sub.append({"titulo": s, "url": reverse("en_construccion", args=[m["clave"]])})
        url = reverse(m["url"]) if m.get("url") else (sub[0]["url"] if sub else "#")
        modulos.append({"clave": m["clave"], "titulo": m["titulo"], "url": url, "sub": sub})
    return {"modulos_menu": modulos}
