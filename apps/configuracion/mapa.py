"""Mapa de todo lo configurable acordado en PROPUESTA.md, ordenado por proceso.
Muestra qué ya se puede configurar y en qué etapa llega lo demás.
tipo: habilitable | parametro | catalogo | regla | plantilla."""

PROCESOS = [
    ("Administración", [
        ("Entidades (centros) y su sector público/privado/FF.AA.", "catalogo", 0, "configuracion:entidades"),
        ("Usuarios por entidad", "catalogo", 0, "configuracion:usuarios"),
        ("Perfiles por función con nombre y permisos", "regla", 0, "configuracion:perfiles"),
        ("Numeración por entidad y tipo", "parametro", 0, "configuracion:secuencias"),
        ("Catálogos centrales editables", "catalogo", 0, "configuracion:catalogos"),
        ("Cuentas de correo propias por entidad", "parametro", 6, None),
    ]),
    ("Contacto", [
        ("Plantillas de mensajes por canal (SMS, WhatsApp, correo)", "plantilla", 6, None),
        ("Filtros disponibles y reglas de exclusión de la convocatoria", "regla", 6, None),
        ("Lugares de colecta (fijos y móviles)", "catalogo", 6, None),
    ]),
    ("Donantes", [
        ("Tipos de documento (RUN, pasaporte, NIP, IPE…)", "catalogo", 0, "configuracion:catalogos"),
        ("Identidad de género, pueblos originarios y países", "catalogo", 0, "configuracion:catalogos"),
        ("Cuestionario dinámico versionado y causas de rechazo", "regla", 1, None),
        ("Rangos del examen médico (peso, presión, Hb, etc.)", "regla", 1, None),
        ("Intervalos entre donaciones por sexo y tipo", "regla", 1, None),
        ("Tipos de donación y de aféresis, con sus productos", "catalogo", 1, None),
        ("Bolsas y kits: producto base y perfil analítico que generan", "catalogo", 1, None),
        ("Clasificación de reacciones adversas del donante (REM)", "catalogo", 1, None),
        ("Regla de terapia hormonal para el sexo de referencia clínica", "regla", 1, None),
        ("Plasma convaleciente y recolección CPH", "habilitable", 1, None),
    ]),
    ("Analítica", [
        ("Pruebas por sección (inmunohematología, serología, NAT) y perfiles analíticos", "catalogo", 2, None),
        ("Recepción de tubos en laboratorio", "habilitable", 0, "configuracion:parametros"),
        ("Búsqueda por unidad (tubo) o por lote (fechas o correlativos)", "parametro", 2, None),
        ("Algoritmo de repetición de reactivos por prueba", "regla", 2, None),
        ("Doble validación de resultados", "habilitable", 0, "configuracion:parametros"),
        ("Bloqueo por control de calidad del analizador", "habilitable", 0, "configuracion:parametros"),
        ("Días para alertar un resultado ISP pendiente", "parametro", 0, "configuracion:parametros"),
    ]),
    ("Gestión de unidades", [
        ("Catálogo de productos y modificaciones permitidas", "catalogo", 3, None),
        ("Control de calidad de componentes", "habilitable", 0, "configuracion:parametros"),
        ("Diseño de etiquetas (bolsa, tubo, compatibilidad, pulsera, caja)", "plantilla", 3, None),
        ("ISBT 128", "habilitable", 0, "configuracion:parametros"),
    ]),
    ("Stock", [
        ("Equipos, posiciones y rangos de temperatura", "catalogo", 4, None),
        ("Mínimos y máximos por grupo y producto (óptimo, bajo, crítico)", "parametro", 4, None),
        ("Aviso de vencimiento por familia de producto", "parametro", 4, None),
        ("Hora de la foto diaria del stock", "parametro", 0, "configuracion:parametros"),
        ("Tiempos de bloqueo por temperatura y sin señal", "parametro", 0, "configuracion:parametros"),
        ("Inventario físico", "habilitable", 4, None),
    ]),
    ("Distribución", [
        ("Guías de despacho por entidad (datos, cabeceras, firmas, logos)", "plantilla", 4, None),
        ("Reglas de recepción (temperatura, tiempo, vigencia, integridad)", "regla", 4, None),
        ("Confirmación de grupo al ingresar", "habilitable", 4, None),
        ("Motivos de devolución", "catalogo", 4, None),
    ]),
    ("Pacientes (UMT)", [
        ("Previsión y tipos de atención", "catalogo", 0, "configuracion:catalogos"),
        ("Vigencia de la muestra y qué controla", "parametro", 0, "configuracion:parametros"),
        ("Edad fértil para preguntar embarazo", "parametro", 0, "configuracion:parametros"),
        ("Emergencia vital (O−, ampliable a O+)", "regla", 5, None),
        ("Duración de la reserva y acción al vencer", "parametro", 5, None),
        ("Procedimientos terapéuticos y sus formularios", "plantilla", 5, None),
        ("Integración con HIS", "habilitable", 0, "configuracion:parametros"),
    ]),
    ("Seguridad transfusional", [
        ("Pulsera de seguridad", "habilitable", 0, "configuracion:parametros"),
        ("Lector obligatorio y doble chequeo junto a la cama", "habilitable", 0, "configuracion:parametros"),
        ("Signos vitales obligatorios y momentos de control", "regla", 5, None),
        ("Tipos, gravedad e imputabilidad de reacciones transfusionales", "catalogo", 5, None),
        ("Períodos de lookback por marcador", "parametro", 8, None),
    ]),
    ("Conexiones", [
        ("Conectores de analizadores y tablas de mapeo", "regla", 7, None),
        ("Conectores de sensores de temperatura", "regla", 7, None),
        ("Proveedores de SMS y WhatsApp", "parametro", 7, None),
    ]),
    ("Explotación de datos", [
        ("Campos y filtros disponibles por perfil para listados", "regla", 6, None),
        ("Mapeo de catálogos a líneas del REM", "regla", 6, None),
        ("Envíos programados de listados", "parametro", 6, None),
    ]),
]

TIPOS = {
    "habilitable": "Habilitable",
    "parametro": "Parámetro",
    "catalogo": "Catálogo",
    "regla": "Regla",
    "plantilla": "Plantilla",
}
