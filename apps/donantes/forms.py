from django import forms
from django.utils import timezone

from apps.configuracion.models import ElementoCatalogo
from apps.core.documentos import DocumentoWidget, validar_en_formulario

from .models import Asistencia, Donante, ReaccionDonante


def _elementos(codigo):
    return ElementoCatalogo.objects.filter(catalogo__codigo=codigo, activo=True)


class BuscarDocumentoForm(forms.Form):
    tipo_documento = forms.ModelChoiceField(label="Tipo de documento", queryset=_elementos("tipo_documento"), empty_label=None)
    numero_documento = forms.CharField(label="Número", max_length=30, widget=DocumentoWidget)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["tipo_documento"].queryset = _elementos("tipo_documento")
        self.fields["numero_documento"].widget.attrs.update({"autofocus": True, "class": "lectura"})

    def clean(self):
        datos = super().clean()
        validar_en_formulario(self)
        return datos


class DonanteForm(forms.ModelForm):
    class Meta:
        model = Donante
        fields = [
            "tipo_documento", "numero_documento", "nombres", "apellido_paterno", "apellido_materno", "fecha_nacimiento",
            "sexo", "identidad_genero", "terapia_hormonal", "pueblo_originario", "pais_nacimiento",
            "direccion", "comuna", "region", "celular", "telefono", "correo",
            "acepta_sms", "acepta_whatsapp", "acepta_correo", "observaciones",
        ]
        widgets = {"fecha_nacimiento": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
                   "observaciones": forms.Textarea(attrs={"rows": 2}), "numero_documento": DocumentoWidget}

    grupos = [
        ("Identificación", ["tipo_documento", "numero_documento", "nombres", "apellido_paterno", "apellido_materno", "fecha_nacimiento"]),
        ("Sexo, identidad y origen", ["sexo", "identidad_genero", "terapia_hormonal", "pueblo_originario", "pais_nacimiento"]),
        ("Contacto", ["direccion", "comuna", "region", "celular", "telefono", "correo"]),
        ("Consentimientos de contacto", ["acepta_sms", "acepta_whatsapp", "acepta_correo"]),
        ("Otros", ["observaciones"]),
    ]

    def __init__(self, *args, editor=None, **kwargs):
        super().__init__(*args, **kwargs)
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
        fields = ["llegada", "clase", "tipo_aferesis", "tipo", "paciente"]
        widgets = {"llegada": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
                   "paciente": forms.HiddenInput()}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.is_bound:
            self.initial.setdefault("llegada", timezone.localtime().replace(second=0, microsecond=0))
        self.fields["llegada"].input_formats = ["%Y-%m-%dT%H:%M"]
        self.fields["tipo_aferesis"].queryset = _elementos("tipo_aferesis")

    def clean(self):
        datos = super().clean()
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
        fields = ["peso", "pas", "pad", "pulso", "temperatura", "hemoglobina"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            f.required = True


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
        fields = ["inicio_extraccion", "bolsa", "lote_bolsa", "volumen_ml", "brazo", "causa_no_terminada"]
        widgets = {"inicio_extraccion": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M")}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for c in ["bolsa", "lote_bolsa", "inicio_extraccion", "volumen_ml", "brazo"]:
            self.fields[c].required = True
        self.fields["inicio_extraccion"].input_formats = ["%Y-%m-%dT%H:%M"]
        self.fields["bolsa"].queryset = _elementos("tipo_bolsa")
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
