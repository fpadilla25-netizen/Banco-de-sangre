"""Parámetros configurables por entidad. Cada etapa agrega los suyos aquí.
El valor por defecto sigue la norma chilena o la decisión acordada en PROPUESTA.md."""

BOOL, ENTERO, TEXTO, HORA = "bool", "entero", "texto", "hora"

PARAMETROS = [
    # Funciones habilitables
    {"clave": "isbt128", "grupo": "Funciones habilitables", "titulo": "Usar ISBT 128", "tipo": BOOL, "defecto": False,
     "ayuda": "Si está deshabilitado se usa la numeración local de la entidad."},
    {"clave": "pulsera", "grupo": "Funciones habilitables", "titulo": "Usar pulsera de seguridad transfusional", "tipo": BOOL, "defecto": False,
     "ayuda": "El número de la pulsera se asigna a los tubos y se lee junto a la cama."},
    {"clave": "integracion_his", "grupo": "Funciones habilitables", "titulo": "Integración con HIS", "tipo": BOOL, "defecto": False,
     "ayuda": "Recibe pacientes y peticiones, y envía resultados (HL7 / FHIR)."},
    {"clave": "control_calidad", "grupo": "Funciones habilitables", "titulo": "Control de calidad de componentes", "tipo": BOOL, "defecto": False,
     "ayuda": "Muestreo periódico de componentes para comprobar que el proceso cumple los estándares (volumen, Hb, leucocitos residuales, plaquetas…). Si está apagado, la opción no aparece en Unidades."},
    # Analítica
    {"clave": "doble_validacion", "grupo": "Analítica", "titulo": "Exigir doble validación de resultados", "tipo": BOOL, "defecto": False,
     "ayuda": "Un segundo usuario distinto debe validar."},
    {"clave": "recepcion_tubos", "grupo": "Analítica", "titulo": "Exigir recepción de tubos en laboratorio", "tipo": BOOL, "defecto": False,
     "ayuda": "Controla que lleguen los tubos enviados desde recolección. Si está deshabilitado, los perfiles pasan directo a la bandeja."},
    {"clave": "bloqueo_qc_analizador", "grupo": "Analítica", "titulo": "Bloquear validación si el control del día no está aprobado", "tipo": BOOL, "defecto": False,
     "ayuda": ""},
    {"clave": "dias_alerta_isp", "grupo": "Analítica", "titulo": "Días para alertar un resultado ISP pendiente", "tipo": ENTERO, "defecto": 15,
     "ayuda": ""},
    # Pacientes / seguridad transfusional
    {"clave": "validez_muestra_horas", "grupo": "Pacientes y seguridad transfusional", "titulo": "Validez de la muestra (horas)", "tipo": ENTERO, "defecto": 72,
     "ayuda": "Para pacientes transfundidos o embarazadas en los últimos 3 meses."},
    {"clave": "lector_obligatorio_cama", "grupo": "Pacientes y seguridad transfusional", "titulo": "Exigir lector en el control junto a la cama", "tipo": BOOL, "defecto": False,
     "ayuda": "Si no se exige, se permite digitar."},
    {"clave": "doble_chequeo_cama", "grupo": "Pacientes y seguridad transfusional", "titulo": "Exigir doble chequeo de un segundo usuario junto a la cama", "tipo": BOOL, "defecto": False,
     "ayuda": ""},
    {"clave": "edad_fertil_min", "grupo": "Pacientes y seguridad transfusional", "titulo": "Edad fértil mínima (años)", "tipo": ENTERO, "defecto": 10, "ayuda": ""},
    {"clave": "edad_fertil_max", "grupo": "Pacientes y seguridad transfusional", "titulo": "Edad fértil máxima (años)", "tipo": ENTERO, "defecto": 55, "ayuda": ""},
    # Stock
    {"clave": "hora_foto_stock", "grupo": "Stock", "titulo": "Hora de la foto diaria del stock", "tipo": HORA, "defecto": "23:59",
     "ayuda": "Alimenta el REM A25 C.5 / C.6."},
    {"clave": "minutos_fuera_rango_bloqueo", "grupo": "Stock", "titulo": "Minutos fuera de rango de temperatura antes de bloquear unidades", "tipo": ENTERO, "defecto": 30,
     "ayuda": ""},
    {"clave": "minutos_sin_senal_sensor", "grupo": "Stock", "titulo": "Minutos sin señal de un sensor antes de alarmar", "tipo": ENTERO, "defecto": 15,
     "ayuda": ""},
]

POR_CLAVE = {p["clave"]: p for p in PARAMETROS}


def grupos():
    orden = []
    for p in PARAMETROS:
        if p["grupo"] not in orden:
            orden.append(p["grupo"])
    return [(g, [p for p in PARAMETROS if p["grupo"] == g]) for g in orden]
