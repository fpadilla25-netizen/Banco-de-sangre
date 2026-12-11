"""Reglas de Donantes. Deciden el sistema y los parámetros de la entidad, no el usuario."""
from datetime import date, timedelta
from decimal import Decimal

from django.utils import timezone

from apps.configuracion.models import Parametro

from .models import Asistencia, Donante


def _p(entidad, clave):
    return Parametro.obtener(entidad, clave)


def rechazo_vigente(donante, hoy=None):
    """La asistencia rechazada que todavía impide donar, o None."""
    hoy = hoy or date.today()
    for a in donante.asistencias.filter(estado=Asistencia.Estado.RECHAZADA, causa_rechazo__isnull=False).order_by("-llegada"):
        if a.rechazo_hasta is None or a.rechazo_hasta >= hoy:
            return a
    return None


def donaciones(donante):
    return donante.asistencias.filter(numero_donacion__isnull=False)


def proxima_fecha(donante, entidad, clase=Asistencia.Clase.SANGRE_TOTAL):
    """Primera fecha en que puede volver a donar según intervalo, máximo anual y rechazos."""
    fechas = [date.today()]
    ultima = donaciones(donante).order_by("-llegada").first()
    if ultima:
        f = timezone.localtime(ultima.llegada).date()
        # Después de sangre total rige el intervalo de sangre total; después de una aféresis, el de aféresis.
        if ultima.clase == Asistencia.Clase.SANGRE_TOTAL:
            dias = _intervalo_st(donante, entidad)
        else:
            dias = _p(entidad, "intervalo_aferesis_dias")
        fechas.append(f + timedelta(days=dias))
    if clase == Asistencia.Clase.SANGRE_TOTAL:
        maximo = _p(entidad, "max_anual_st_mujer" if donante.sexo_referencia == Donante.Sexo.MUJER else "max_anual_st_hombre")
        ultimas = list(donaciones(donante).filter(clase=Asistencia.Clase.SANGRE_TOTAL).order_by("-llegada")[:maximo])
        if len(ultimas) >= maximo:
            mas_antigua = timezone.localtime(ultimas[-1].llegada).date()
            fechas.append(mas_antigua + timedelta(days=365))
    vigente = rechazo_vigente(donante)
    if vigente:
        fechas.append(date.max if vigente.rechazo_hasta is None else vigente.rechazo_hasta + timedelta(days=1))
    return max(fechas)


def _intervalo_st(donante, entidad):
    return _p(entidad, "intervalo_st_mujer_dias" if donante.sexo_referencia == Donante.Sexo.MUJER else "intervalo_st_hombre_dias")


def elegibilidad(donante, entidad, clase=Asistencia.Clase.SANGRE_TOTAL, hoy=None):
    """Lista de motivos que impiden atenderlo hoy. Vacía = puede continuar."""
    hoy = hoy or date.today()
    motivos = []
    edad = donante.edad(hoy)
    if edad < _p(entidad, "edad_donante_min"):
        motivos.append(f"Tiene {edad} años; la edad mínima es {_p(entidad, 'edad_donante_min')}.")
    if edad > _p(entidad, "edad_donante_max"):
        motivos.append(f"Tiene {edad} años; la edad máxima es {_p(entidad, 'edad_donante_max')}.")
    vigente = rechazo_vigente(donante, hoy)
    if vigente:
        hasta = "permanente" if vigente.rechazo_hasta is None else f"hasta el {vigente.rechazo_hasta:%d-%m-%Y}"
        motivos.append(f"Rechazo vigente ({hasta}): {vigente.causa_rechazo}.")
    proxima = proxima_fecha(donante, entidad, clase)
    if not vigente and proxima > hoy:
        motivos.append(f"Aún no cumple el intervalo entre donaciones: puede donar desde el {proxima:%d-%m-%Y}.")
    if donante.asistencias.filter(estado__in=[Asistencia.Estado.EN_CURSO, Asistencia.Estado.APTA]).exists():
        motivos.append("Ya tiene una atención abierta; continúala en vez de crear otra.")
    return motivos


def evaluar_examen(asistencia):
    """Valores fuera de rango con su causa sugerida: [(texto, código de causa)]. Vacía = apto."""
    e, d = asistencia.entidad, asistencia.donante
    fuera = []
    if asistencia.peso is not None and asistencia.peso < _p(e, "peso_min_kg"):
        fuera.append((f"Peso {asistencia.peso} kg, mínimo {_p(e, 'peso_min_kg')} kg", "PESO"))
    if asistencia.pas is not None and not _p(e, "pas_min") <= asistencia.pas <= _p(e, "pas_max"):
        fuera.append((f"Presión sistólica {asistencia.pas}, rango {_p(e, 'pas_min')}–{_p(e, 'pas_max')}", "PA"))
    if asistencia.pad is not None and not _p(e, "pad_min") <= asistencia.pad <= _p(e, "pad_max"):
        fuera.append((f"Presión diastólica {asistencia.pad}, rango {_p(e, 'pad_min')}–{_p(e, 'pad_max')}", "PA"))
    if asistencia.pulso is not None and not _p(e, "pulso_min") <= asistencia.pulso <= _p(e, "pulso_max"):
        fuera.append((f"Pulso {asistencia.pulso}, rango {_p(e, 'pulso_min')}–{_p(e, 'pulso_max')}", "PULSO"))
    if asistencia.temperatura is not None:
        maxima = Decimal(_p(e, "temp_max_decimas")) / 10
        if asistencia.temperatura > maxima:
            fuera.append((f"Temperatura {asistencia.temperatura} °C, máximo {maxima}", "TEMP"))
    if asistencia.hemoglobina is not None:
        clave = "hb_min_mujer_decimas" if d.sexo_referencia == Donante.Sexo.MUJER else "hb_min_hombre_decimas"
        minima = Decimal(_p(e, clave)) / 10
        if asistencia.hemoglobina < minima:
            ref = "mujer" if d.sexo_referencia == Donante.Sexo.MUJER else "hombre"
            fuera.append((f"Hemoglobina {asistencia.hemoglobina} g/dL, mínimo {minima} (referencia {ref})", "HB"))
    return fuera


def hasta_por_causa(causa, hoy=None):
    hoy = hoy or date.today()
    return None if causa.duracion_dias is None else hoy + timedelta(days=causa.duracion_dias)


def tipo_donante(donante, entidad=None, hoy=None):
    """Clasificación automática (no la elige el usuario):
    - nuevo: nunca ha donado;
    - habitual: tiene al menos N donaciones en los últimos M meses (parámetros);
    - repetido: ya donó antes, pero no cumple lo de habitual."""
    hoy = hoy or timezone.localdate()
    entidad = entidad or donante.entidad_registro
    hechas = donante.asistencias.filter(estado__in=[Asistencia.Estado.DONADA, Asistencia.Estado.NO_TERMINADA])
    if not hechas.exists():
        return "nuevo"
    desde = hoy - timedelta(days=30 * _p(entidad, "meses_donante_habitual"))
    recientes = hechas.filter(inicio_extraccion__date__gte=desde).count()
    return "habitual" if recientes >= _p(entidad, "donaciones_donante_habitual") else "repetido"


TIPOS_DONANTE = {"nuevo": "Donante nuevo", "repetido": "Donante repetido", "habitual": "Donante habitual"}
