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
    # Donantes (valores iniciales según MINSAL; editables por entidad)
    {"clave": "edad_donante_min", "grupo": "Donantes", "titulo": "Edad mínima para donar (años)", "tipo": ENTERO, "defecto": 18, "ayuda": ""},
    {"clave": "edad_donante_max", "grupo": "Donantes", "titulo": "Edad máxima para donar (años)", "tipo": ENTERO, "defecto": 65, "ayuda": ""},
    {"clave": "intervalo_st_hombre_dias", "grupo": "Donantes", "titulo": "Días entre donaciones de sangre total, sexo de referencia hombre", "tipo": ENTERO, "defecto": 90,
     "ayuda": "MINSAL: cada 3 meses."},
    {"clave": "intervalo_st_mujer_dias", "grupo": "Donantes", "titulo": "Días entre donaciones de sangre total, sexo de referencia mujer", "tipo": ENTERO, "defecto": 120,
     "ayuda": "MINSAL: cada 4 meses."},
    {"clave": "max_anual_st_hombre", "grupo": "Donantes", "titulo": "Máximo de donaciones de sangre total al año, hombre", "tipo": ENTERO, "defecto": 4, "ayuda": ""},
    {"clave": "max_anual_st_mujer", "grupo": "Donantes", "titulo": "Máximo de donaciones de sangre total al año, mujer", "tipo": ENTERO, "defecto": 3, "ayuda": ""},
    {"clave": "intervalo_aferesis_dias", "grupo": "Donantes", "titulo": "Días mínimos después de una aféresis", "tipo": ENTERO, "defecto": 14, "ayuda": ""},
    {"clave": "peso_min_kg", "grupo": "Donantes", "titulo": "Peso mínimo (kg)", "tipo": ENTERO, "defecto": 50, "ayuda": ""},
    {"clave": "pas_min", "grupo": "Donantes", "titulo": "Presión sistólica mínima (mmHg)", "tipo": ENTERO, "defecto": 90, "ayuda": ""},
    {"clave": "pas_max", "grupo": "Donantes", "titulo": "Presión sistólica máxima (mmHg)", "tipo": ENTERO, "defecto": 180, "ayuda": ""},
    {"clave": "pad_min", "grupo": "Donantes", "titulo": "Presión diastólica mínima (mmHg)", "tipo": ENTERO, "defecto": 50, "ayuda": ""},
    {"clave": "pad_max", "grupo": "Donantes", "titulo": "Presión diastólica máxima (mmHg)", "tipo": ENTERO, "defecto": 100, "ayuda": ""},
    {"clave": "pulso_min", "grupo": "Donantes", "titulo": "Pulso mínimo (lpm)", "tipo": ENTERO, "defecto": 50, "ayuda": ""},
    {"clave": "pulso_max", "grupo": "Donantes", "titulo": "Pulso máximo (lpm)", "tipo": ENTERO, "defecto": 100, "ayuda": ""},
    {"clave": "temp_max_decimas", "grupo": "Donantes", "titulo": "Temperatura máxima (décimas de °C, p. ej. 375 = 37,5 °C)", "tipo": ENTERO, "defecto": 375, "ayuda": ""},
    {"clave": "hb_min_hombre_decimas", "grupo": "Donantes", "titulo": "Hemoglobina mínima hombre (décimas de g/dL, p. ej. 135 = 13,5)", "tipo": ENTERO, "defecto": 135,
     "ayuda": "Valor inicial a confirmar con la norma vigente."},
    {"clave": "hb_min_mujer_decimas", "grupo": "Donantes", "titulo": "Hemoglobina mínima mujer (décimas de g/dL, p. ej. 125 = 12,5)", "tipo": ENTERO, "defecto": 125,
     "ayuda": "Valor inicial a confirmar con la norma vigente."},
    {"clave": "meses_donante_habitual", "grupo": "Donantes", "titulo": "Meses que se miran para clasificar a un donante como habitual", "tipo": ENTERO, "defecto": 24,
     "ayuda": "Nuevo = nunca ha donado; habitual = al menos N donaciones en este período; repetido = ya donó, pero no es habitual."},
    {"clave": "donaciones_donante_habitual", "grupo": "Donantes", "titulo": "Donaciones en ese período para ser donante habitual", "tipo": ENTERO, "defecto": 2, "ayuda": ""},
    {"clave": "etiquetas_por_donacion", "grupo": "Donantes", "titulo": "Etiquetas que se imprimen por donación", "tipo": ENTERO, "defecto": 6,
     "ayuda": "Bolsa madre, satélites y tubos. Se imprimen con el número de donación y su código de barras."},
    {"clave": "imprimir_etiquetas_al_asignar", "grupo": "Donantes", "titulo": "Imprimir las etiquetas automáticamente al asignar el número de donación", "tipo": BOOL, "defecto": False,
     "ayuda": "Si está apagado, se imprimen con el botón «Imprimir etiquetas»."},
    {"clave": "meses_terapia_hormonal", "grupo": "Donantes", "titulo": "Meses de terapia hormonal estable para usar el sexo de identidad como referencia clínica", "tipo": ENTERO, "defecto": 12,
     "ayuda": "Referencia Irlanda/Reino Unido; no hay norma chilena específica."},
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
