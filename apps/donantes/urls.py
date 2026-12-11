from django.urls import path

from . import views

app_name = "donantes"

urlpatterns = [
    path("registro/", views.registro, name="registro"),
    path("registro/donante/nuevo/", views.donante_nuevo, name="donante_nuevo"),
    path("registro/donante/<int:donante>/asistencia/", views.nueva_asistencia, name="nueva_asistencia"),
    path("registro/asistencia/<int:pk>/", views.asistencia, name="asistencia"),
    path("registro/asistencia/<int:pk>/etiquetas/", views.etiquetas, name="etiquetas"),
    path("registro/pacientes/buscar/", views.buscar_paciente, name="buscar_paciente"),
    path("registro/pacientes/nuevo/", views.nuevo_paciente, name="nuevo_paciente"),
    path("busqueda/", views.busqueda, name="busqueda"),
    path("busqueda/donante/<int:pk>/", views.ficha, name="ficha"),
    path("busqueda/donante/<int:pk>/editar/", views.donante_editar, name="editar"),
]
