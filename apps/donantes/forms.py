import re

from django import forms
from django.utils import timezone

from apps.configuracion.models import ElementoCatalogo
from apps.core.documentos import DocumentoWidget, validar_en_formulario

from .models import Asistencia, Donante, ReaccionDonante


def _elementos(codigo):
    return ElementoCatalogo.objects.filter(catalogo__codigo=codigo, activo=True)


class BuscarDocumentoForm(forms.Form):
    tipo_documento = forms.ModelChoiceField(label="Tipo de documento", queryset=_elementos("tipo_documento"), empty_label=None)
    numero_documento = forms.CharField(label="Número", max_length=30, widget=DocumentoWidget,
                                       help_text="También puedes buscar por N° de donante (DN…).")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["tipo_documento"].queryset = _elementos("tipo_documento")
        self.fields["numero_documento"].widget.attrs.update({"autofocus": True, "class": "lectura"})

    def clean(self):
        datos = super().clean()
        texto = (datos.get("numero_documento") or "").strip().upper().replace(" ", "")
        m = re.fullmatch(r"DN-?(\d{1,6})", texto)
        if m:  # N° de donante: no se valida como documento
            datos["numero_donante"] = f"DN{int(m.group(1)):06d}"
            return datos
        validar_en_formulario(self)
        return datos


class DonanteForm(forms.ModelForm):
    class Meta:
        model = Donante
        fields = [
            "tipo_documento", "numero_documento", "nombres", "nombre_social", "apellido_paterno", "apellido_materno", "fecha_nacimiento",
            "sexo", "identidad_genero", "terapia_hormonal", "pueblo_originario", "pais_nacimiento",
            "estado_civil", "nivel_estudios", "ocupacion",
            "direccion", "comuna", "region", "celular", "telefono", "correo",
            "acepta_sms", "acepta_whatsapp", "acepta_correo", "acepta_llamada", "acepta_carta",
            "lugar_preferido", "tipo_donacion_habitual", "observaciones",
        ]
        widgets = {"fecha_nacimiento": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
                   "observaciones": forms.Textarea(attrs={"rows": 2}), "numero_documento": DocumentoWidget}

    grupos = [
        ("Identificación", ["tipo_documento", "numero_documento", "nombres", "nombre_social", "apellido_paterno", "apellido_materno", "fecha_nacimiento"]),
        ("Sexo, identidad y origen", ["sexo", "identidad_genero", "terapia_hormonal", "pueblo_originario", "pais_nacimiento"]),
        ("Datos sociales", ["estado_civil", "nivel_estudios", "ocupacion"]),
        ("Contacto", ["direccion", "comuna", "region", "celular", "telefono", "correo"]),
        ("Convocatoria", ["acepta_sms", "acepta_whatsapp", "acepta_correo", "acepta_llamada", "acepta_carta", "lugar_preferido", "tipo_donacion_habitual"]),
        ("Otros", ["observaciones"]),
    ]

    def __init__(self, *args, editor=None, **kwargs):
        super().__init__(*args, **kwargs)
        for campo, catalogo in [("estado_civil", "estado_civil"), ("nivel_estudios", "nivel_estudios"), ("ocupacion", "ocupacion"),
                                ("lugar_preferido", "lugar_colecta")]:
            self.fields[campo].queryset = _elementos(catalogo)
        # Quien no pertenece a un centro (superusuario) indica en qué centro se registra.
        self.pide_centro = editor is not None and not editor.entidad_id and not self.instance.pk
        if self.pide_centro:
            from apps.core.models import Entidad
            self.fields["centro"] = forms.ModelChoiceField(
                label="Centro que registra", queryset=Entidad.objects.filter(activa=True),
                help_text="Entraste sin centro asignado: indica en cuál se registra el donante.")

    def secciones(self):
        grupos = list(self.grupos)
        if getattr(self, "pide_centro", False):
            grupos.insert(0, ("Centro", ["centro"]))
        return [(titulo, [self[c] for c in campos]) for titulo, campos in grupos]

    def clean(self):
        datos = super().clean()
        validar_en_formulario(self)
        return datos


class NuevaAsistenciaForm(forms.ModelForm):
    class Meta:
        model = Asistencia
        fields = ["llegada", "lugar_colecta", "sesion", "clase", "tipo_aferesis", "tipo", "paciente"]
        widgets = {"llegada": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
                   "paciente": forms.HiddenInput()}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.is_bound:
            self.initial.setdefault("llegada", timezone.localtime().replace(second=0, microsecond=0))
        self.fields["llegada"].input_formats = ["%Y-%m-%dT%H:%M"]
        self.fields["tipo_aferesis"].queryset = _elementos("tipo_aferesis")
        self.fields["lugar_colecta"].queryset = _elementos("lugar_colecta")
        self.fields["lugar_colecta"].help_text = "Si lo dejas vacío, se registra en la sede."
        if not self.is_bound and not self.instance.pk:
            sede = _elementos("lugar_colecta").filter(codigo="SEDE").first()
            if sede:
                self.initial.setdefault("lugar_colecta", sede.pk)

    def clean(self):
        datos = super().clean()
        if not datos.get("lugar_colecta"):
            datos["lugar_colecta"] = _elementos("lugar_colecta").filter(codigo="SEDE").first()
        # Sangre total no lleva tipo de aféresis; solo la reposición lleva paciente.
        if datos.get("clase") == Asistencia.Clase.SANGRE_TOTAL:
            datos["tipo_aferesis"] = None
        elif not datos.get("tipo_aferesis"):
            self.add_error("tipo_aferesis", "Indica el tipo de aféresis.")
        if datos.get("tipo") != Asistencia.Tipo.REPOSICION:
            datos["paciente"] = None
        elif not datos.get("paciente"):
            self.add_error(None, "Busca y elige el paciente por el que viene a donar.")
        return datos


class PacienteRapidoForm(forms.ModelForm):
    class Meta:
        from apps.pacientes.models import Paciente
        model = Paciente
        fields = ["tipo_documento", "numero_documento", "nombres", "apellido_paterno", "apellido_materno", "fecha_nacimiento", "sexo"]
        widgets = {"fecha_nacimiento": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"), "numero_documento": DocumentoWidget}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["tipo_documento"].queryset = _elementos("tipo_documento")
        self.fields["tipo_documento"].empty_label = None

    def clean(self):
        datos = super().clean()
        validar_en_formulario(self)
        return datos


class CuestionarioForm(forms.ModelForm):
    class Meta:
        model = Asistencia
        fields = ["consejeria_vih", "cuestionario_ok"]

    def clean(self):
        datos = super().clean()
        if not datos.get("cuestionario_ok"):
            raise forms.ValidationError("Si el cuestionario tiene una causa de rechazo, usa «Rechazar» e indica la causa.")
        return datos


class ExamenForm(forms.ModelForm):
    class Meta:
        model = Asistencia
        fields = ["peso", "pas", "pad", "pulso", "temperatura", "hemoglobina", "altura_cm", "hematocrito", "medicacion", "restriccion_productos"]
        widgets = {"restriccion_productos": forms.CheckboxSelectMultiple}

    OBLIGATORIOS = ["peso", "pas", "pad", "pulso", "temperatura", "hemoglobina"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for c in self.OBLIGATORIOS:
            self.fields[c].required = True
        self.fields["restriccion_productos"].queryset = _elementos("restriccion_producto")


class RechazoForm(forms.ModelForm):
    class Meta:
        model = Asistencia
        fields = ["causa_rechazo", "rechazo_hasta", "rechazo_detalle"]
        widgets = {"rechazo_hasta": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["causa_rechazo"].required = True
        self.fields["causa_rechazo"].queryset = _elementos("causa_rechazo")
        self.fields["rechazo_hasta"].help_text = "Se propone según la duración de la causa. Vacío = rechazo permanente."


class ExtraccionForm(forms.ModelForm):
    no_terminada = forms.BooleanField(label="La donación no se terminó", required=False)

    class Meta:
        model = Asistencia
        fields = ["inicio_extraccion", "bolsa", "lote_bolsa", "serie_bolsa", "vencimiento_kit", "equipo_balanza", "volumen_ml", "brazo",
                  "duracion_min", "pas_extraccion", "pad_extraccion", "pulso_extraccion", "retiro_donante", "incidentes", "causa_no_terminada"]
        widgets = {"inicio_extraccion": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
                   "vencimiento_kit": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
                   "retiro_donante": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
                   "incidentes": forms.CheckboxSelectMultiple}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for c in ["bolsa", "lote_bolsa", "inicio_extraccion", "volumen_ml", "brazo"]:
            self.fields[c].required = True
        self.fields["inicio_extraccion"].input_formats = ["%Y-%m-%dT%H:%M"]
        self.fields["equipo_balanza"].queryset = _elementos("equipo_balanza")
        self.fields["incidentes"].queryset = _elementos("incidente_extraccion")
        # La sangre total usa bolsa; la aféresis usa kit (con vencimiento). Los kits del catálogo tienen código KIT-…
        bolsas = _elementos("tipo_bolsa")
        if self.instance.clase == Asistencia.Clase.AFERESIS:
            self.fields["bolsa"].queryset = bolsas.filter(codigo__istartswith="KIT")
            self.fields["bolsa"].label, self.fields["lote_bolsa"].label = "Kit", "Lote del kit"
            self.fields["serie_bolsa"].label = "Serie del kit"
            self.fields["vencimiento_kit"].required = True
        else:
            self.fields["bolsa"].queryset = bolsas.exclude(codigo__istartswith="KIT")
            self.fields["bolsa"].label, self.fields["lote_bolsa"].label = "Bolsa", "Lote de la bolsa"
            self.fields["serie_bolsa"].label = "Serie de la bolsa"
            del self.fields["vencimiento_kit"]
        if not self.is_bound and not self.initial.get("inicio_extraccion"):
            self.initial["inicio_extraccion"] = timezone.localtime().replace(second=0, microsecond=0)

    def clean(self):
        datos = super().clean()
        if datos.get("no_terminada") and not datos.get("causa_no_terminada"):
            self.add_error("causa_no_terminada", "Indica por qué no se terminó.")
        return datos


class ReaccionForm(forms.ModelForm):
    class Meta:
        model = ReaccionDonante
        fields = ["tipo", "momento", "gravedad", "manejo"]
        widgets = {"manejo": forms.Textarea(attrs={"rows": 2})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["tipo"].queryset = _elementos("reaccion_donante")
