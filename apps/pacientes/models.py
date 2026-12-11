"""Pacientes. Por ahora la ficha básica, que usa Donantes para la donación de reposición.
La UMT (peticiones, muestras, compatibilidad, transfusión) se construye en la etapa 5."""
from django.db import models

from apps.core.models import Entidad


def _catalogo(codigo):
    return {"catalogo__codigo": codigo, "activo": True}


class Paciente(models.Model):
    class Sexo(models.TextChoices):
        MUJER = "M", "Mujer"
        HOMBRE = "H", "Hombre"

    entidad_registro = models.ForeignKey(Entidad, on_delete=models.PROTECT, related_name="+", verbose_name="centro que lo registró")
    tipo_documento = models.ForeignKey("configuracion.ElementoCatalogo", on_delete=models.PROTECT, related_name="+",
                                       limit_choices_to=_catalogo("tipo_documento"), verbose_name="tipo de documento")
    numero_documento = models.CharField("número de documento", max_length=30)
    nombres = models.CharField(max_length=120)
    apellido_paterno = models.CharField("apellido paterno", max_length=80)
    apellido_materno = models.CharField("apellido materno", max_length=80, blank=True)
    fecha_nacimiento = models.DateField("fecha de nacimiento", null=True, blank=True)
    sexo = models.CharField("sexo registral", max_length=1, choices=Sexo.choices, blank=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "paciente"
        verbose_name_plural = "pacientes"
        constraints = [models.UniqueConstraint(fields=["tipo_documento", "numero_documento"], name="documento_unico_paciente")]
        ordering = ["apellido_paterno", "apellido_materno", "nombres"]

    def __str__(self):
        return " ".join(x for x in [self.nombres, self.apellido_paterno, self.apellido_materno] if x)

    def save(self, *args, **kwargs):
        self.numero_documento = self.numero_documento.strip().upper()
        super().save(*args, **kwargs)
