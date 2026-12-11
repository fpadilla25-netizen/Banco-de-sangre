import base64

from django import forms
from django.db.models import Q

from apps.core.models import Entidad, Perfil, Secuencia, Usuario

from .models import Catalogo, ElementoCatalogo
from .registro import BOOL, ENTERO, HORA, grupos


FIRMA_MAX_BYTES = 300 * 1024


class EntidadForm(forms.ModelForm):
    class Meta:
        model = Entidad
        fields = ["codigo", "nombre", "tipo", "sector", "activa"]


class UsuarioForm(forms.ModelForm):
    clave = forms.CharField(
        label="Contraseña", required=False, widget=forms.PasswordInput,
        help_text="Obligatoria al crear. Al editar, déjala vacía para no cambiarla.",
    )
    perfiles = forms.ModelMultipleChoiceField(queryset=Perfil.objects.all(), widget=forms.CheckboxSelectMultiple)
    firma_archivo = forms.FileField(
        label="Firma", required=False, widget=forms.FileInput(attrs={"accept": "image/png,image/jpeg"}),
        help_text="Imagen PNG o JPG de la firma, hasta 300 KB, idealmente con fondo blanco o transparente. Sale en los informes de los resultados que este usuario valide.",
    )
    quitar_firma = forms.BooleanField(label="Quitar la firma actual", required=False)

    class Meta:
        model = Usuario
        fields = ["username", "first_name", "last_name", "email", "entidad", "is_active"]
        labels = {"username": "Usuario", "is_active": "Activo"}

    def __init__(self, *args, editor=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["entidad"].required = True
        if editor and not editor.is_superuser:
            self.fields["entidad"].queryset = Entidad.objects.filter(pk=editor.entidad_id)
            self.fields["perfiles"].queryset = Perfil.objects.filter(Q(entidad__isnull=True) | Q(entidad_id=editor.entidad_id))
        if self.instance.pk:
            self.fields["perfiles"].initial = Perfil.objects.filter(user=self.instance)

    def clean(self):
        datos = super().clean()
        if not self.instance.pk and not datos.get("clave"):
            self.add_error("clave", "Indica una contraseña para el nuevo usuario.")
        archivo = datos.get("firma_archivo")
        if archivo:
            contenido = archivo.read()
            if len(contenido) > FIRMA_MAX_BYTES:
                self.add_error("firma_archivo", "La imagen pesa más de 300 KB. Recórtala o redúcela.")
            elif contenido.startswith(b"\x89PNG\r\n\x1a\n"):
                self._firma = "data:image/png;base64," + base64.b64encode(contenido).decode()
            elif contenido.startswith(b"\xff\xd8\xff"):
                self._firma = "data:image/jpeg;base64," + base64.b64encode(contenido).decode()
            else:
                self.add_error("firma_archivo", "La firma debe ser una imagen PNG o JPG.")
        entidad = datos.get("entidad")
        ajenos = [p.nombre for p in datos.get("perfiles", []) if p.entidad_id and p.entidad_id != getattr(entidad, "pk", None)]
        if ajenos:
            self.add_error("perfiles", "Estos perfiles son de otro centro: " + ", ".join(ajenos) + ".")
        return datos

    def save(self, commit=True):
        usuario = super().save(commit=False)
        if self.cleaned_data.get("clave"):
            usuario.set_password(self.cleaned_data["clave"])
        if getattr(self, "_firma", None):
            usuario.firma = self._firma
        elif self.cleaned_data.get("quitar_firma"):
            usuario.firma = ""
        usuario.save()
        usuario.groups.set(self.cleaned_data["perfiles"])
        return usuario


class PerfilForm(forms.ModelForm):
    """Datos del perfil. Los accesos (módulos y opciones) se marcan en la matriz de la misma pantalla."""

    class Meta:
        model = Perfil
        fields = ["nombre", "entidad", "tipo_funcional", "descripcion"]
        labels = {"nombre": "Nombre del perfil", "entidad": "Centro u hospital", "tipo_funcional": "Función"}

    def __init__(self, *args, editor=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.editor = editor
        if editor and not editor.is_superuser:
            self.fields["entidad"].queryset = Entidad.objects.filter(pk=editor.entidad_id)
            self.fields["entidad"].required = True
            self.fields["entidad"].empty_label = None

    def clean(self):
        datos = super().clean()
        nombre, entidad = datos.get("nombre"), datos.get("entidad")
        if nombre:
            repetido = Perfil.objects.filter(nombre=nombre, entidad=entidad).exclude(pk=self.instance.pk)
            if repetido.exists():
                self.add_error("nombre", "Ya existe un perfil con ese nombre en este centro.")
        return datos


class SecuenciaForm(forms.ModelForm):
    class Meta:
        model = Secuencia
        fields = ["entidad", "tipo", "prefijo", "largo", "siguiente"]

    def __init__(self, *args, editor=None, **kwargs):
        super().__init__(*args, **kwargs)
        if editor and not editor.is_superuser:
            self.fields["entidad"].queryset = Entidad.objects.filter(pk=editor.entidad_id)


class CatalogoForm(forms.ModelForm):
    class Meta:
        model = Catalogo
        fields = ["codigo", "nombre", "descripcion"]


CATALOGOS_CON_DURACION = {"causa_rechazo"}


class ElementoForm(forms.ModelForm):
    class Meta:
        model = ElementoCatalogo
        fields = ["codigo", "nombre", "orden", "duracion_dias", "formato", "activo"]

    def __init__(self, *args, catalogo=None, **kwargs):
        super().__init__(*args, **kwargs)
        if catalogo is None or catalogo.codigo not in CATALOGOS_CON_DURACION:
            del self.fields["duracion_dias"]
        if catalogo is None or catalogo.codigo != "tipo_documento":
            del self.fields["formato"]
        else:
            from apps.core.documentos import FORMATOS
            self.fields["formato"] = forms.ChoiceField(label="Formato del número", choices=FORMATOS, required=False,
                                                      help_text=self.fields["formato"].help_text)


class ParametrosForm(forms.Form):
    """Un campo por parámetro del registro, agrupado como en el registro."""

    def __init__(self, *args, valores=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.grupos = []
        for grupo, params in grupos():
            nombres = []
            for p in params:
                if p["tipo"] == BOOL:
                    campo = forms.BooleanField(required=False)
                elif p["tipo"] == ENTERO:
                    campo = forms.IntegerField(min_value=0)
                elif p["tipo"] == HORA:
                    campo = forms.TimeField(widget=forms.TimeInput(attrs={"type": "time"}, format="%H:%M"))
                else:
                    campo = forms.CharField()
                campo.label = p["titulo"]
                campo.help_text = p["ayuda"]
                campo.initial = (valores or {}).get(p["clave"], p["defecto"])
                self.fields[p["clave"]] = campo
                nombres.append(p["clave"])
            self.grupos.append((grupo, nombres))

    def grupos_de_campos(self):
        return [(g, [self[n] for n in nombres]) for g, nombres in self.grupos]

    def valores(self):
        datos = {}
        for clave, valor in self.cleaned_data.items():
            datos[clave] = valor.strftime("%H:%M") if hasattr(valor, "strftime") else valor
        return datos
