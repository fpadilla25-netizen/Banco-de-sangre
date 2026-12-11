"""Donantes: ficha del donante y cada asistencia (atención del día → donación).

El donante es único en todo el sistema (una sola base para todos los centros), así
las reglas de intervalo y rechazo consideran sus donaciones en cualquier centro.
Cada asistencia pertenece al centro que la atendió.
"""
import uuid
from datetime import date

from django.conf import settings
from django.db import models

from apps.core.models import DeEntidad, Entidad


def _catalogo(codigo):
    return {"catalogo__codigo": codigo, "activo": True}


class Donante(models.Model):
    class Sexo(models.TextChoices):
        MUJER = "M", "Mujer"
        HOMBRE = "H", "Hombre"

    class TerapiaHormonal(models.TextChoices):
        NO = "no", "No"
        MENOS = "menos", "Sí, menos tiempo del parámetro o dosis no estable"
        ESTABLE = "estable", "Sí, estable por el tiempo del parámetro o más"

    numero = models.CharField("N° de donante", max_length=20, unique=True, editable=False)
    entidad_registro = models.ForeignKey(Entidad, on_delete=models.PROTECT, verbose_name="centro que lo registró", related_name="+")
    tipo_documento = models.ForeignKey("configuracion.ElementoCatalogo", on_delete=models.PROTECT, related_name="+",
                                       limit_choices_to=_catalogo("tipo_documento"), verbose_name="tipo de documento")
    numero_documento = models.CharField("número de documento", max_length=30)
    nombres = models.CharField(max_length=120)
    apellido_paterno = models.CharField("apellido paterno", max_length=80)
    apellido_materno = models.CharField("apellido materno", max_length=80, blank=True)
    fecha_nacimiento = models.DateField("fecha de nacimiento")
    sexo = models.CharField("sexo registral", max_length=1, choices=Sexo.choices)
    identidad_genero = models.ForeignKey("configuracion.ElementoCatalogo", on_delete=models.PROTECT, related_name="+",
                                         limit_choices_to=_catalogo("identidad_genero"), verbose_name="identidad de género")
    terapia_hormonal = models.CharField("terapia hormonal de afirmación de género", max_length=10,
                                        choices=TerapiaHormonal.choices, default=TerapiaHormonal.NO)
    pueblo_originario = models.ForeignKey("configuracion.ElementoCatalogo", on_delete=models.PROTECT, related_name="+",
                                          limit_choices_to=_catalogo("pueblo_originario"), verbose_name="pueblo originario")
    pais_nacimiento = models.ForeignKey("configuracion.ElementoCatalogo", on_delete=models.PROTECT, related_name="+",
                                        limit_choices_to=_catalogo("pais"), verbose_name="país de nacimiento")
    direccion = models.CharField("dirección", max_length=200, blank=True)
    comuna = models.CharField(max_length=80, blank=True)
    region = models.ForeignKey("configuracion.ElementoCatalogo", on_delete=models.PROTECT, related_name="+", null=True, blank=True,
                               limit_choices_to=_catalogo("region"), verbose_name="región")
    celular = models.CharField(max_length=30, blank=True)
    telefono = models.CharField("teléfono", max_length=30, blank=True)
    correo = models.EmailField(blank=True)
    acepta_sms = models.BooleanField("acepta contacto por SMS", default=False)
    acepta_whatsapp = models.BooleanField("acepta contacto por WhatsApp", default=False)
    acepta_correo = models.BooleanField("acepta contacto por correo", default=False)
    grupo = models.CharField("grupo ABO/Rh", max_length=4, blank=True, help_text="Lo completa Analítica al validar.")
    observaciones = models.TextField(blank=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "donante"
        verbose_name_plural = "donantes"
        constraints = [models.UniqueConstraint(fields=["tipo_documento", "numero_documento"], name="documento_unico_donante")]
        ordering = ["apellido_paterno", "apellido_materno", "nombres"]

    def __str__(self):
        return self.nombre_completo

    def save(self, *args, **kwargs):
        self.numero_documento = self.numero_documento.strip().upper()
        nuevo = not self.pk
        if nuevo:
            # Número provisorio único; al tener id se fija el definitivo (sin choques entre usuarios).
            self.numero = f"NUEVO-{uuid.uuid4().hex[:12]}"
        super().save(*args, **kwargs)
        if nuevo:
            self.numero = f"DN{self.pk:06d}"
            Donante.objects.filter(pk=self.pk).update(numero=self.numero)

    @property
    def nombre_completo(self):
        return " ".join(x for x in [self.nombres, self.apellido_paterno, self.apellido_materno] if x)

    def edad(self, hoy=None):
        hoy = hoy or date.today()
        n = self.fecha_nacimiento
        return hoy.year - n.year - ((hoy.month, hoy.day) < (n.month, n.day))

    @property
    def sexo_referencia(self):
        """Sexo de referencia clínica para Hb, intervalos y volemia.

        Persona trans con terapia hormonal estable: se usa el sexo de su identidad.
        En cualquier otro caso, el sexo registral."""
        codigo = self.identidad_genero.codigo if self.identidad_genero_id else ""
        if self.terapia_hormonal == self.TerapiaHormonal.ESTABLE and codigo in ("HT", "MT"):
            return self.Sexo.HOMBRE if codigo == "HT" else self.Sexo.MUJER
        return self.sexo

    @property
    def canales(self):
        return [n for n, ok in [("SMS", self.acepta_sms), ("WhatsApp", self.acepta_whatsapp), ("correo", self.acepta_correo)] if ok]


class Asistencia(DeEntidad):
    """Una visita del donante: llegada, elegibilidad, cuestionario, examen y, si queda apto, la donación."""

    class Clase(models.TextChoices):
        SANGRE_TOTAL = "ST", "Sangre total"
        AFERESIS = "AF", "Aféresis"

    class Tipo(models.TextChoices):
        ALTRUISTA = "altruista", "Altruista"
        REPOSICION = "reposicion", "Reposición"
        AUTOLOGA = "autologa", "Autóloga"
        CONVALECIENTE = "convaleciente", "Plasma convaleciente"

    class Estado(models.TextChoices):
        EN_CURSO = "en_curso", "En atención"
        RECHAZADA = "rechazada", "Rechazada"
        APTA = "apta", "Apta, pendiente de extracción"
        DONADA = "donada", "Donación realizada"
        NO_TERMINADA = "no_terminada", "Donación no terminada"

    class Brazo(models.TextChoices):
        IZQ = "izq", "Izquierdo"
        DER = "der", "Derecho"

    donante = models.ForeignKey(Donante, on_delete=models.PROTECT, related_name="asistencias")
    llegada = models.DateTimeField("fecha y hora de llegada")
    clase = models.CharField("tipo de donación", max_length=2, choices=Clase.choices, default=Clase.SANGRE_TOTAL)
    tipo_aferesis = models.ForeignKey("configuracion.ElementoCatalogo", on_delete=models.PROTECT, related_name="+", null=True, blank=True,
                                      limit_choices_to=_catalogo("tipo_aferesis"), verbose_name="tipo de aféresis")
    tipo = models.CharField("modalidad", max_length=15, choices=Tipo.choices, default=Tipo.ALTRUISTA)
    paciente = models.ForeignKey("pacientes.Paciente", on_delete=models.PROTECT, null=True, blank=True, related_name="donaciones_reposicion",
                                 verbose_name="paciente por el que dona")
    estado = models.CharField(max_length=15, choices=Estado.choices, default=Estado.EN_CURSO)
    atendido_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")

    # Cuestionario
    consejeria_vih = models.BooleanField("consejería VIH pre donación realizada", default=False)
    cuestionario_ok = models.BooleanField("cuestionario respondido sin causas de rechazo", default=False)

    # Examen médico
    peso = models.DecimalField("peso (kg)", max_digits=5, decimal_places=1, null=True, blank=True)
    pas = models.PositiveIntegerField("presión sistólica (mmHg)", null=True, blank=True)
    pad = models.PositiveIntegerField("presión diastólica (mmHg)", null=True, blank=True)
    pulso = models.PositiveIntegerField("pulso (lpm)", null=True, blank=True)
    temperatura = models.DecimalField("temperatura (°C)", max_digits=3, decimal_places=1, null=True, blank=True)
    hemoglobina = models.DecimalField("hemoglobina (g/dL)", max_digits=4, decimal_places=1, null=True, blank=True)
    examinado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+", null=True, blank=True)

    # Rechazo
    causa_rechazo = models.ForeignKey("configuracion.ElementoCatalogo", on_delete=models.PROTECT, related_name="+", null=True, blank=True,
                                      limit_choices_to=_catalogo("causa_rechazo"), verbose_name="causa de rechazo")
    rechazo_hasta = models.DateField("rechazado hasta", null=True, blank=True, help_text="Vacío con causa = rechazo permanente.")
    rechazo_detalle = models.CharField("detalle del rechazo", max_length=200, blank=True)

    # Donación
    numero_donacion = models.CharField("N° de donación", max_length=30, unique=True, null=True, blank=True)
    etiquetas_impresas = models.PositiveIntegerField("veces que se imprimieron las etiquetas", default=0)
    bolsa = models.ForeignKey("configuracion.ElementoCatalogo", on_delete=models.PROTECT, related_name="+", null=True, blank=True,
                              limit_choices_to=_catalogo("tipo_bolsa"), verbose_name="bolsa o kit")
    lote_bolsa = models.CharField("lote de la bolsa o kit", max_length=40, blank=True)
    inicio_extraccion = models.DateTimeField("fecha de extracción", null=True, blank=True)
    volumen_ml = models.PositiveIntegerField("volumen (mL)", null=True, blank=True)
    brazo = models.CharField(max_length=3, choices=Brazo.choices, blank=True)
    extraido_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+", null=True, blank=True,
                                     verbose_name="flebotomista u operador")
    causa_no_terminada = models.CharField("causa de donación no terminada", max_length=200, blank=True)

    class Meta:
        verbose_name = "asistencia"
        verbose_name_plural = "asistencias"
        ordering = ["-llegada"]

    def __str__(self):
        return f"{self.numero_donacion or 'Asistencia'} · {self.donante} · {self.llegada:%d-%m-%Y %H:%M}"

    @property
    def aceptada(self):
        return self.estado in (self.Estado.APTA, self.Estado.DONADA, self.Estado.NO_TERMINADA)

    @property
    def paso(self):
        """Paso actual del registro de donación."""
        if self.estado == self.Estado.RECHAZADA:
            return "fin"
        if self.estado == self.Estado.EN_CURSO:
            return "examen" if self.cuestionario_ok else "cuestionario"
        if self.estado == self.Estado.APTA:
            # El número de donación se asigna en el examen médico, apenas el donante queda apto.
            return "extraccion" if self.numero_donacion else "examen"
        return "fin"


class ReaccionDonante(models.Model):
    """Reacción adversa del donante (REM A25 A.3). Se puede registrar o corregir después, con traza."""

    class Momento(models.TextChoices):
        DURANTE = "durante", "Durante la donación"
        DESPUES = "despues", "Después de la donación"

    class Gravedad(models.TextChoices):
        LEVE = "leve", "Leve"
        MODERADA = "moderada", "Moderada"
        GRAVE = "grave", "Grave"

    asistencia = models.ForeignKey(Asistencia, on_delete=models.PROTECT, related_name="reacciones")
    tipo = models.ForeignKey("configuracion.ElementoCatalogo", on_delete=models.PROTECT, related_name="+",
                             limit_choices_to=_catalogo("reaccion_donante"), verbose_name="tipo de reacción")
    momento = models.CharField(max_length=10, choices=Momento.choices, default=Momento.DURANTE)
    gravedad = models.CharField(max_length=10, choices=Gravedad.choices, default=Gravedad.LEVE)
    manejo = models.TextField("manejo", blank=True)
    registrado = models.DateTimeField(auto_now_add=True)
    registrado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")

    class Meta:
        verbose_name = "reacción del donante"
        verbose_name_plural = "reacciones del donante"

    def __str__(self):
        return f"{self.tipo} ({self.get_gravedad_display()})"
