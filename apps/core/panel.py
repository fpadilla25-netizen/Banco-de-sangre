"""Indicadores del dashboard de Inicio. Cada etapa conecta los suyos a datos reales;
mientras tanto se muestran con la etapa en que se activan."""

from apps.auditoria.models import RegistroAuditoria

KPI, TABLA, LISTA = "kpi", "tabla", "lista"


def _actividad(usuario):
    filas = [
        [r.fecha.strftime("%d-%m %H:%M"), r.usuario_texto, r.get_accion_display(), r.objeto]
        for r in RegistroAuditoria.objects.para_usuario(usuario)[:8]
    ]
    return {"encabezados": ["Fecha", "Usuario", "Acción", "Objeto"], "filas": filas}


def _funciones_habilitadas(usuario):
    from apps.configuracion.models import Parametro
    from apps.configuracion.registro import BOOL, PARAMETROS

    if not usuario.entidad_id:
        return {"items": ["Ingresaste como superusuario: los parámetros son por entidad."]}
    activas = [p["titulo"] for p in PARAMETROS if p["tipo"] == BOOL and Parametro.obtener(usuario.entidad, p["clave"])]
    return {"items": activas or ["Ninguna función opcional habilitada."]}


def _usuarios_activos(usuario):
    from .models import Usuario

    return {"valor": Usuario.objects.filter(is_active=True, is_superuser=False).filter(
        **({} if usuario.is_superuser else {"entidad_id": usuario.entidad_id})).count()}


def _donantes_hoy(usuario):
    from django.utils import timezone

    from apps.donantes.models import Asistencia

    hoy = Asistencia.objects.para_usuario(usuario).filter(llegada__date=timezone.localdate())
    return {"valor": hoy.count()}


def _rechazos_hoy(usuario):
    from django.db.models import Count
    from django.utils import timezone

    from apps.donantes.models import Asistencia

    filas = (Asistencia.objects.para_usuario(usuario)
             .filter(llegada__date=timezone.localdate(), estado=Asistencia.Estado.RECHAZADA)
             .values("causa_rechazo__nombre").annotate(n=Count("id")).order_by("-n"))
    return {"items": [f"{f['causa_rechazo__nombre']}: {f['n']}" for f in filas] or ["Sin rechazos hoy."]}


WIDGETS = {
    # Centro de sangre
    "donantes_hoy": {"titulo": "Donantes atendidos hoy", "proceso": "Donantes", "tipo": KPI, "etapa": 1, "datos": _donantes_hoy},
    "donantes_rechazados": {"titulo": "Rechazos de hoy por causa", "proceso": "Donantes", "tipo": LISTA, "etapa": 1, "datos": _rechazos_hoy},
    "citas_hoy": {"titulo": "Citas de hoy", "proceso": "Contacto", "tipo": TABLA, "etapa": 6},
    "pendientes_analitica": {"titulo": "Donaciones con pruebas pendientes", "proceso": "Analítica", "tipo": KPI, "etapa": 2},
    "reactivos_pendientes": {"titulo": "Reactivos en estudio y envíos ISP pendientes", "proceso": "Analítica", "tipo": TABLA, "etapa": 2},
    "por_validar": {"titulo": "Resultados por validar", "proceso": "Analítica", "tipo": KPI, "etapa": 2},
    "en_cuarentena": {"titulo": "Unidades en cuarentena", "proceso": "Unidades", "tipo": KPI, "etapa": 3},
    "produccion_hoy": {"titulo": "Producción de hoy por componente", "proceso": "Unidades", "tipo": LISTA, "etapa": 3},
    # Comunes
    "stock_grupo": {"titulo": "Stock disponible por grupo (semáforo)", "proceso": "Stock", "tipo": TABLA, "etapa": 4},
    "por_vencer": {"titulo": "Unidades por vencer", "proceso": "Stock", "tipo": TABLA, "etapa": 4},
    "alarmas_temperatura": {"titulo": "Alarmas de temperatura abiertas", "proceso": "Stock", "tipo": LISTA, "etapa": 4},
    "despachos_transito": {"titulo": "Despachos en tránsito y por recibir", "proceso": "Distribución", "tipo": TABLA, "etapa": 4},
    # UMT
    "peticiones_pendientes": {"titulo": "Peticiones pendientes por prioridad", "proceso": "Pacientes", "tipo": TABLA, "etapa": 5},
    "muestras_espera": {"titulo": "Muestras en espera sin petición", "proceso": "Pacientes", "tipo": KPI, "etapa": 5},
    "reservas_vencer": {"titulo": "Reservas por vencer", "proceso": "Pacientes", "tipo": TABLA, "etapa": 5},
    "transfusiones_curso": {"titulo": "Transfusiones en curso (control 15 min)", "proceso": "Seguridad transfusional", "tipo": TABLA, "etapa": 5},
    "reacciones_abiertas": {"titulo": "Reacciones transfusionales en estudio", "proceso": "Seguridad transfusional", "tipo": KPI, "etapa": 5},
    # Disponibles hoy
    "actividad": {"titulo": "Actividad reciente", "proceso": "Administración", "tipo": TABLA, "etapa": 0, "datos": _actividad},
    "funciones": {"titulo": "Funciones habilitadas en mi centro", "proceso": "Administración", "tipo": LISTA, "etapa": 0, "datos": _funciones_habilitadas},
    "usuarios_activos": {"titulo": "Usuarios activos", "proceso": "Administración", "tipo": KPI, "etapa": 0, "datos": _usuarios_activos},
}

POR_DEFECTO = {
    "centro_sangre": ["donantes_hoy", "pendientes_analitica", "por_validar", "en_cuarentena", "stock_grupo",
                      "reactivos_pendientes", "por_vencer", "citas_hoy", "actividad"],
    "banco": ["donantes_hoy", "por_validar", "en_cuarentena", "stock_grupo", "por_vencer", "actividad"],
    "umt": ["peticiones_pendientes", "muestras_espera", "reacciones_abiertas", "stock_grupo", "reservas_vencer",
            "transfusiones_curso", "por_vencer", "despachos_transito", "actividad"],
    "hospital": ["peticiones_pendientes", "transfusiones_curso", "stock_grupo", "actividad"],
    None: ["actividad", "usuarios_activos", "funciones"],
}


def por_defecto(usuario):
    tipo = usuario.entidad.tipo if usuario.entidad_id else None
    return list(POR_DEFECTO.get(tipo, POR_DEFECTO[None]))


def armar(usuario, claves):
    tarjetas = []
    for clave in claves:
        w = WIDGETS.get(clave)
        if not w:
            continue
        datos = w["datos"](usuario) if "datos" in w else None
        tarjetas.append({"clave": clave, **{k: v for k, v in w.items() if k != "datos"}, "datos": datos})
    return tarjetas
