from django.urls import path

from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("modulo/<slug:modulo>/", views.en_construccion, name="en_construccion"),
]
