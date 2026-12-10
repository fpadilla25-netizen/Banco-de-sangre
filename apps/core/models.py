from django.contrib.auth.models import AbstractUser, Group
from django.core.exceptions import ValidationError
from django.db import models, transaction


class Entidad(models.Model):
    """Centro, hospital o servicio que usa el sistema. Se agregan dinámicamente."""

    class Tipo(models.TextChoices):
        CENTRO_SANGRE = "centro_sangre", "Centro de sangre"
        BANCO = "banco", "Banco de sangre"
        UMT = "umt", "Unidad de medicina transfusional"
        HOSPITAL = "hospital", "Hospital / clínica"

    class Sector(models.TextChoices):
        PUBLICO = "publico", "Público"
        PRIVADO = "privado", "Privado"
        FFAA = "ffaa", "FF.AA."

    codigo = models.CharField("código", max_length=20, unique=True)
    nombre = models.CharField(max_length=200)
    tipo = models.CharField(max_length=20, choices=Tipo.choices)
    sector = models.CharField(
        max_length=10, choices=Sector.choices, help_text="Lo usa el REM al distribuir."
    )
    activa = models.BooleanField(default=True)
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "entidad"
        verbose_name_plural = "entidades"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Perfil(Group):
    """Perfil por función. El nombre y los permisos son configurables."""

    class TipoFuncional(models.TextChoices):
        ADMINISTRATIVO = "administrativo", "Administrativo"
        TECNICO = "tecnico", "Técnico"
        PROFESIONAL = "profesional", "Profesional"
        ADMINISTRADOR = "administrador", "Administrador"

    entidad = models.ForeignKey(
        "Entidad", on_delete=models.PROTECT, null=True, blank=True,
        help_text="Centro u hospital dueño del perfil. Vacío: perfil general, disponible para todos.",
    )
    nombre = models.CharField(max_length=120, default="")
    tipo_funcional = models.CharField(max_length=20, choices=TipoFuncional.choices)
    descripcion = models.TextField("descripción", blank=True)
    accesos = models.JSONField(
        default=list, blank=True,
        help_text="Módulos que ve y opciones que puede usar (claves de menu.py).",
    )

    class Meta:
        verbose_name = "perfil"
        verbose_name_plural = "perfiles"
        constraints = [models.UniqueConstraint(fields=["entidad", "nombre"], name="perfil_unico_por_entidad")]

    def __str__(self):
        return f"{self.nombre} ({self.entidad.codigo})" if self.entidad_id else self.nombre

    @property
    def resumen_modulos(self):
        from .menu import modulos_con_acceso

        if self.tipo_funcional == self.TipoFuncional.ADMINISTRADOR:
            return "Todos (administrador)"
        mods = modulos_con_acceso()
        vistos = sum(1 for m in mods if m["clave"] in (self.accesos or []))
        return f"{vistos} de {len(mods)}"

    @property
    def cantidad_usuarios(self):
        return self.user_set.count()

    def save(self, *args, **kwargs):
        # El nombre del grupo de Django debe ser único en todo el sistema;
        # cada hospital puede repetir nombres, así que se antepone su código.
        if not self.nombre:
            self.nombre = self.name
        self.name = f"{self.entidad.codigo} · {self.nombre}" if self.entidad_id else self.nombre
        super().save(*args, **kwargs)


class Usuario(AbstractUser):
    entidad = models.ForeignKey(
        Entidad,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="usuarios",
        help_text="Cada usuario ve solo los datos de su entidad. Vacío solo para superusuarios.",
    )
    firma = models.TextField(
        blank=True, default="",
        help_text="Imagen de la firma (PNG o JPG) guardada en la base de datos. Sale en los informes de lo que este usuario valida.",
    )

    class Meta:
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"

    def clean(self):
        super().clean()
        if not self.is_superuser and self.entidad_id is None:
            raise ValidationError({"entidad": "Todo usuario que no es superusuario debe tener una entidad."})

    @property
    def perfiles(self):
        return Perfil.objects.filter(user=self)


class DeEntidadQuerySet(models.QuerySet):
    def para_usuario(self, usuario):
        """Cada usuario ve solo los datos de su entidad (el superusuario ve todo)."""
        if usuario.is_superuser:
            return self
        return self.filter(entidad_id=usuario.entidad_id)


class DeEntidad(models.Model):
    """Base para todo dato que pertenece a una entidad."""

    entidad = models.ForeignKey(Entidad, on_delete=models.PROTECT)

    objects = DeEntidadQuerySet.as_manager()

    class Meta:
        abstract = True


class Secuencia(DeEntidad):
    """Numeración configurable por entidad (donaciones, peticiones, muestras, etc.)."""

    class Tipo(models.TextChoices):
        DONACION = "donacion", "Donación"
        PETICION = "peticion", "Petición"
        MUESTRA = "muestra", "Muestra"
        DESPACHO = "despacho", "Despacho"

    tipo = models.CharField(max_length=20, choices=Tipo.choices)
    prefijo = models.CharField(max_length=10, blank=True)
    largo = models.PositiveSmallIntegerField(default=7, help_text="Dígitos del correlativo.")
    siguiente = models.PositiveBigIntegerField(default=1)

    class Meta:
        verbose_name = "secuencia de numeración"
        verbose_name_plural = "secuencias de numeración"
        constraints = [models.UniqueConstraint(fields=["entidad", "tipo"], name="secuencia_unica")]

    def __str__(self):
        return f"{self.entidad} · {self.get_tipo_display()}"

    @classmethod
    def tomar_numero(cls, entidad, tipo):
        """Entrega el siguiente número sin repetir, aun con usuarios simultáneos."""
        with transaction.atomic():
            sec = cls.objects.select_for_update().get(entidad=entidad, tipo=tipo)
            numero = f"{sec.prefijo}{str(sec.siguiente).zfill(sec.largo)}"
            sec.siguiente += 1
            sec.save(update_fields=["siguiente"])
        return numero


class PanelUsuario(models.Model):
    """Indicadores que cada usuario eligió para su Inicio, en orden."""

    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE, related_name="panel")
    widgets = models.JSONField(default=list)

    class Meta:
        verbose_name = "panel de inicio"
        verbose_name_plural = "paneles de inicio"

    def __str__(self):
        return f"Panel de {self.usuario}"

    @classmethod
    def claves_de(cls, usuario):
        from .panel import por_defecto

        panel = cls.objects.filter(usuario=usuario).first()
        return panel.widgets if panel else por_defecto(usuario)
