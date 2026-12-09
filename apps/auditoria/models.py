from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.db import models

from apps.core.models import DeEntidadQuerySet


class RegistroAuditoria(models.Model):
    """Registro inalterable de cada acción: fecha, hora, usuario y qué cambió."""

    class Accion(models.TextChoices):
        CREAR = "crear", "Crear"
        MODIFICAR = "modificar", "Modificar"
        ELIMINAR = "eliminar", "Eliminar"
        INGRESO = "ingreso", "Ingreso al sistema"
        SALIDA = "salida", "Salida del sistema"
        INGRESO_FALLIDO = "ingreso_fallido", "Ingreso fallido"

    fecha = models.DateTimeField(auto_now_add=True, db_index=True)
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    usuario_texto = models.CharField(max_length=150, blank=True, help_text="Se conserva aunque el usuario se elimine.")
    entidad = models.ForeignKey("core.Entidad", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")
    accion = models.CharField(max_length=20, choices=Accion.choices)
    modelo = models.CharField(max_length=100, blank=True)
    objeto_id = models.CharField(max_length=64, blank=True)
    objeto = models.CharField(max_length=255, blank=True)
    cambios = models.JSONField(default=dict, blank=True)
    ip = models.GenericIPAddressField(null=True, blank=True)

    objects = DeEntidadQuerySet.as_manager()

    class Meta:
        verbose_name = "registro de auditoría"
        verbose_name_plural = "auditoría"
        ordering = ["-fecha", "-id"]

    def __str__(self):
        return f"{self.fecha:%d-%m-%Y %H:%M:%S} {self.usuario_texto} {self.accion} {self.modelo}"

    def save(self, *args, **kwargs):
        if self.pk:
            raise PermissionDenied("La auditoría no se puede modificar.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise PermissionDenied("La auditoría no se puede eliminar.")
