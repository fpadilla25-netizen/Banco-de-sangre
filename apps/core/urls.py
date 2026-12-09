from django.urls import path

from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("modulo/<slug:modulo>/<int:indice>/", views.submenu, name="submenu"),
]
