from django.db import models

from apps.core.models import DeEntidad

from .registro import POR_CLAVE


class Parametro(DeEntidad):
    """Valor de un parámetro para una entidad. Si no existe, rige el valor por defecto."""

    clave = models.CharField(max_length=60)
    valor = models.JSONField()

    class Meta:
        verbose_name = "parámetro"
        verbose_name_plural = "parámetros"
        constraints = [models.UniqueConstraint(fields=["entidad", "clave"], name="parametro_unico")]

    def __str__(self):
        return f"{POR_CLAVE.get(self.clave, {}).get('titulo', self.clave)} = {self.valor}"

    @classmethod
    def obtener(cls, entidad, clave):
        fila = cls.objects.filter(entidad=entidad, clave=clave).first()
        return fila.valor if fila else POR_CLAVE[clave]["defecto"]


class Catalogo(models.Model):
    """Catálogo central editable (estandarizado para todas las entidades)."""

    codigo = models.SlugField("código", max_length=40, unique=True)
    nombre = models.CharField(max_length=120)
    descripcion = models.TextField("descripción", blank=True)

    class Meta:
        verbose_name = "catálogo"
        verbose_name_plural = "catálogos"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class ElementoCatalogo(models.Model):
    catalogo = models.ForeignKey(Catalogo, on_delete=models.PROTECT, related_name="elementos")
    codigo = models.CharField("código", max_length=40)
    nombre = models.CharField(max_length=200)
    orden = models.PositiveIntegerField(default=0)
    duracion_dias = models.PositiveIntegerField(
        "duración (días)", null=True, blank=True,
        help_text="Solo para causas de rechazo: días de rechazo temporal. Vacío = rechazo permanente.",
    )
    formato = models.CharField(
        "formato del número", max_length=10, blank=True, default="",
        help_text="Solo para tipos de documento: cómo se valida el número (RUN = cuerpo + dígito verificador).",
    )
    activo = models.BooleanField(default=True, help_text="Desactivar en vez de borrar, para no perder la trazabilidad.")

    class Meta:
        verbose_name = "elemento de catálogo"
        verbose_name_plural = "elementos de catálogo"
        ordering = ["orden", "nombre"]
        constraints = [models.UniqueConstraint(fields=["catalogo", "codigo"], name="elemento_unico")]

    def __str__(self):
        return self.nombre
