"""Validación de documentos de identidad según el formato configurado en el tipo de documento.

Cada tipo de documento (catálogo tipo_documento) tiene un formato: «libre» o «run» (RUN/RUT chileno,
cuerpo de 7 u 8 dígitos y dígito verificador módulo 11). Agregar un formato nuevo es agregar una función aquí.
"""
import re

from django import forms
from django.core.exceptions import ValidationError

LIBRE, RUN = "libre", "run"
FORMATOS = [(LIBRE, "Libre"), (RUN, "RUN chileno (cuerpo + dígito verificador)")]


def digito_verificador(cuerpo):
    suma, factor = 0, 2
    for d in reversed(cuerpo):
        suma += int(d) * factor
        factor = 2 if factor == 7 else factor + 1
    resto = 11 - suma % 11
    return {11: "0", 10: "K"}.get(resto, str(resto))


def separar_run(texto):
    """'12.345.678-5' → ('12345678', '5'). Sin guion, el último carácter es el dígito verificador."""
    limpio = re.sub(r"[.\s]", "", (texto or "").upper())
    if "-" in limpio:
        cuerpo, _, dv = limpio.partition("-")
    else:
        cuerpo, dv = limpio[:-1], limpio[-1:]
    return cuerpo, dv


def normalizar(formato, texto):
    """Devuelve el número en su forma canónica o lanza ValidationError con un mensaje claro."""
    texto = (texto or "").strip().upper()
    if formato != RUN:
        return texto
    cuerpo, dv = separar_run(texto)
    if not cuerpo.isdigit() or not 7 <= len(cuerpo) <= 8:
        raise ValidationError("El RUN debe tener 7 u 8 dígitos antes del dígito verificador.")
    if not dv or dv not in "0123456789K":
        raise ValidationError("Falta el dígito verificador (0-9 o K).")
    esperado = digito_verificador(cuerpo)
    if dv != esperado:
        raise ValidationError(f"El dígito verificador no corresponde al RUN {cuerpo} (debería ser {esperado}).")
    return f"{cuerpo}-{dv}"


def formato_de(tipo):
    return getattr(tipo, "formato", LIBRE) or LIBRE


def mapa_formatos():
    from apps.configuracion.models import ElementoCatalogo

    return {str(pk): f or LIBRE for pk, f in ElementoCatalogo.objects.filter(
        catalogo__codigo="tipo_documento").values_list("pk", "formato")}


def validar_en_formulario(form, campo_tipo="tipo_documento", campo_numero="numero_documento"):
    """Para usar en clean(): normaliza el número según el formato del tipo elegido."""
    tipo, numero = form.cleaned_data.get(campo_tipo), form.cleaned_data.get(campo_numero)
    if tipo is None or not numero:
        return
    try:
        form.cleaned_data[campo_numero] = normalizar(formato_de(tipo), numero)
    except ValidationError as e:
        form.add_error(campo_numero, e)


class DocumentoWidget(forms.TextInput):
    """Número de documento con casilla aparte para el dígito verificador cuando el tipo elegido es RUN.
    Los nombres no cambian (numero_documento y numero_documento_dv), así los enlaces ?numero_documento=… siguen sirviendo."""
    template_name = "core/widgets/documento.html"

    def get_context(self, name, value, attrs):
        cuerpo, dv = value or "", ""
        if value and re.fullmatch(r"\d{7,8}-[\dK]", str(value).upper()):
            cuerpo, dv = str(value).upper().split("-")
        ctx = super().get_context(name, cuerpo, attrs)
        ctx["widget"].update({"dv": dv, "formatos": mapa_formatos()})
        return ctx

    def value_from_datadict(self, data, files, name):
        cuerpo = (data.get(name) or "").strip()
        dv = (data.get(name + "_dv") or "").strip()
        return f"{cuerpo}-{dv}" if dv and "-" not in cuerpo else cuerpo
