from django.urls import path

from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("inicio/personalizar/", views.personalizar, name="personalizar"),
    path("modulo/<slug:modulo>/<int:indice>/", views.submenu, name="submenu"),
]
