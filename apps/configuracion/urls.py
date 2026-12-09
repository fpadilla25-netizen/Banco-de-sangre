from django.urls import path

from . import views

app_name = "configuracion"


def crud(prefijo, vista, nombre):
    return [
        path(f"{prefijo}/", vista.as_view(), name=nombre),
        path(f"{prefijo}/nuevo/", vista.as_view(), {"nuevo": True}, name=f"{nombre}_nuevo"),
        path(f"{prefijo}/<int:pk>/", vista.as_view(), name=f"{nombre}_editar"),
    ]


urlpatterns = [
    path("", views.Panel.as_view(), name="panel"),
    path("parametros/", views.Parametros.as_view(), name="parametros"),
    path("catalogos/<int:catalogo>/elementos/", views.Elementos.as_view(), name="elementos"),
    path("catalogos/<int:catalogo>/elementos/nuevo/", views.Elementos.as_view(), {"nuevo": True}, name="elementos_nuevo"),
    path("catalogos/<int:catalogo>/elementos/<int:pk>/", views.Elementos.as_view(), name="elementos_editar"),
    *crud("entidades", views.Entidades, "entidades"),
    *crud("usuarios", views.Usuarios, "usuarios"),
    *crud("perfiles", views.Perfiles, "perfiles"),
    *crud("numeracion", views.Secuencias, "secuencias"),
    *crud("catalogos", views.Catalogos, "catalogos"),
]
