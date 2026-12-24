"""Menú del Estilo B: módulos en la barra superior y submenús horizontales por módulo.

Cada submenú lista sus procesos en el orden lógico acordado (PROPUESTA.md), siguiendo
el recorrido de la bolsa: donante → donación → análisis → producto → stock → paciente.
Un submenú con "url" ya está construido; los demás muestran sus procesos y la etapa
del plan en que se construyen."""


from django.utils.text import slugify


def s(titulo, etapa, procesos, url=None, requiere=None, vista=None):
    """requiere: clave de un parámetro habilitable; si está apagado, el submenú no aparece.
    vista: plantilla con la vista previa (datos de ejemplo) mientras se construye la función real."""
    return {"titulo": titulo, "etapa": etapa, "procesos": procesos, "url": url, "requiere": requiere, "vista": vista}


MODULOS = [
    {"clave": "inicio", "titulo": "Inicio", "url": "inicio", "sub": []},
    {"clave": "contacto", "titulo": "Contacto", "sub": [
        s(vista="core/previas/convocatoria.html", titulo="Convocatoria", etapa=6, procesos=[
            ("Definir filtros", "Motivo, grupo y Rh, sexo, edad, fecha de última donación, tipo de donante, comuna o lugar, y canal con consentimiento. Se combinan todos."),
            ("Reglas automáticas", "El sistema excluye a quienes no pueden donar: rechazos permanentes, rechazos temporales no cumplidos, intervalo desde la última donación y sin consentimiento del canal."),
            ("Revisar donantes que cumplen", "Vista previa con el total y la lista; se puede quitar a alguien con motivo."),
            ("¿Crear como colecta?", "Si se marca sí, se crea la colecta en el lugar convocado: dirección, fecha, horario, meta de donantes y responsable."),
            ("Invitar", "SMS, WhatsApp o correo con plantilla; nunca se envían resultados. Queda trazado quién, a quién y con qué filtros."),
            ("Seguimiento", "Respuestas, confirmaciones y cancelaciones, citas agendadas y asistencia real; al cerrar la colecta, aptos y rechazados (REM)."),
        ]),
    ]},
    {"clave": "donantes", "titulo": "Donantes", "sub": [
        s(url="donantes:registro", titulo="Registro de donación", etapa=1, procesos=[
            ("Buscar al donante", "Por tipo y número de documento (RUN, pasaporte, NIP, IPE u otro). Si no existe, se abre su ficha de registro."),
            ("Ficha de registro (si es nuevo o hay que actualizarla)", "Datos personales, identidad de género y sexo de referencia clínica, pueblo originario, país de nacimiento, contacto y consentimientos por canal."),
            ("Registrar la asistencia", "Fecha y hora de llegada (propuestas por el sistema), tipo de donación (sangre total o aféresis; el tipo de aféresis solo se habilita si es aféresis) y modalidad (altruista, reposición, autóloga, plasma convaleciente); en reposición se busca y elige el paciente por nombre o documento. Si vino por una convocatoria o colecta, se asocia."),
            ("Verificar elegibilidad", "Intervalo desde su última donación y rechazos vigentes; si no cumple, el sistema no deja continuar y muestra el motivo."),
            ("Cuestionario", "Encuesta dinámica vigente y consejería VIH pre (REM A19a); una respuesta que rechaza genera el rechazo."),
            ("Examen médico", "Peso, presión sistólica y diastólica, pulso, temperatura y Hb; apto o rechazo con causa y duración."),
            ("Número de donación", "Solo para quien queda apto: se genera con un botón en la extracción, desde el correlativo del centro."),
            ("Extracción", "Número de donación con un botón (correlativo configurable del centro); fecha de extracción, bolsa o kit (con lote), volumen, brazo y quién extrae."),
            ("Al grabar la extracción (automático)", "El sistema crea dos cosas con el número de donación: el producto base en stock, en estado En cuarentena, y el perfil analítico con sus pruebas, que llega directo a Analítica. Ambos los define la configuración de la bolsa o el kit."),
            ("Reacciones adversas", "Durante o después de la donación, con su clasificación (REM A25 A.3); editables después, con traza."),
        ]),
        s(url="donantes:busqueda", titulo="Búsqueda de información", etapa=1, procesos=[
            ("Buscar", "Por tipo y número de documento, nombre y apellidos, número de donante o número de donación."),
            ("Ficha del donante", "Datos, grupo, estado (apto, rechazo temporal o permanente) y consentimientos."),
            ("Historial", "Cada asistencia y donación con sus resultados, productos generados y destino, rechazos, reacciones y mensajes."),
            ("Notificaciones y estudios", "Resultados reactivos, consejería post, lookback y estudios TRALI abiertos sobre el donante."),
        ]),
    ]},
    {"clave": "analitica", "titulo": "Analítica", "sub": [
        s(vista="core/previas/analitica_bandeja.html", titulo="Analítica", etapa=2, procesos=[
            ("Bandeja de trabajo", "Los perfiles analíticos llegan solos desde la extracción. Se filtra por sección: inmunohematología, serología o NAT (y por estado, fecha o colecta)."),
            ("Recepción de tubos (habilitable)", "Solo si se quiere controlar que llegaron a laboratorio los tubos enviados desde recolección (p. ej. 5 y no 8). Si no está habilitada, se omite."),
            ("Ingresar resultados", "Manual, archivo o analizador; grupo ABO/Rh, anticuerpos y fenotipo, serologías y NAT."),
            ("Algoritmo de reactivos", "Inicial → duplicado → repetidamente reactiva → envío ISP; las repeticiones se generan solas. Resolución de pools NAT."),
            ("Validación", "Un nivel o doble validación según parámetro; grupo confirmatorio; una discrepancia o alerta del equipo detiene el proceso."),
            ("Liberación analítica", "Con todo validado y negativo, el producto base sale de cuarentena según las reglas."),
            ("ISP y confirmatorios", "Envío y vuelta de resultados trazados; descarte, notificación al donante y lookback si corresponde."),
        ]),
        s(vista="core/previas/analitica_buscar.html", titulo="Buscar información", etapa=2, procesos=[
            ("Elegir modo", "Por unidad o por lote."),
            ("Por unidad", "Se lee (pistolea) el tubo o se digita el número; aparece el perfil analítico completo."),
            ("Cabecera", "Número de donación, donante, clase y tipo de donación, fecha de muestra, grupo y si ya está clasificada, y estado general del perfil."),
            ("Detalle de pruebas", "Cada prueba con su resultado, si está validada o no (quién y cuándo), y las repeticiones generadas por el algoritmo."),
            ("Por lote", "Rango de fechas de muestra (del día A al día B) o rango de correlativos (p. ej. del 01 al 010); lista con el estado de cada perfil y acceso a su detalle."),
        ]),
    ]},
    {"clave": "unidades", "titulo": "Unidades", "sub": [
        s("Fraccionamiento", 3, [
            ("Seleccionar el producto base", "Creado al grabar la extracción; el sistema verifica que los componentes puedan obtenerse de esa bolsa o kit."),
            ("Generar componentes", "GR, plasma, plaquetas, crio… cada uno con su código, volumen y vencimiento, heredando la cuarentena y el número de donación."),
            ("Etiquetar", "Etiqueta de producto (local o ISBT 128)."),
        ]),
        s("Modificaciones", 3, [
            ("Elegir proceso permitido", "Irradiar, leucorreducir, lavar, alicuotar, pool… según el catálogo del producto."),
            ("Crear producto nuevo", "Nuevo código, sin perder la trazabilidad del origen; se reetiqueta."),
        ]),
        s("Control de calidad", 3, requiere="control_calidad", procesos=[
            ("Seleccionar muestra", "El sistema elige componentes según la frecuencia configurada por producto (p. ej. 1% de la producción, con un mínimo mensual)."),
            ("Registrar parámetros", "Volumen, hemoglobina, leucocitos residuales, recuento de plaquetas, factor VIII, esterilidad, etc., según el producto."),
            ("Evaluar", "Cumple o no cumple frente a lo esperado; una desviación abre un plan de acción. Indicadores para acreditación."),
        ]),
        s("Descartes", 3, [
            ("Descartar producto", "Causa del catálogo (reactiva, vencimiento, cadena de frío, etc.; REM C.1/C.2)."),
        ]),
    ]},
    {"clave": "stock", "titulo": "Stock", "sub": [
        s(vista="core/previas/stock_existencias.html", titulo="Existencias", etapa=4, procesos=[
            ("Ver el stock del momento", "Solo lo que está contabilizado en el almacén de tu centro; lo despachado a una UMT o centro externo ya no se cuenta aquí, pero conserva su información y trazabilidad."),
            ("Filtrar", "Por cualquier estado definido (disponible, en cuarentena, pendiente de validar, reservada a un paciente, entregada para transfundir, vencida, bloqueada…), y por producto, familia, grupo y Rh."),
            ("Semáforo y alertas", "Óptimo, bajo o crítico por grupo y producto; vencimientos próximos por familia."),
            ("Ficha de la unidad", "Al abrir una unidad: su estado, producto, grupo, vencimiento, ubicación (equipo y posición) y temperatura del equipo donde está, con su historial completo."),
        ]),
        s(vista="core/previas/stock_inventario.html", titulo="Inventario físico", etapa=4, procesos=[
            ("Elegir la familia", "Glóbulos rojos, plaquetas, plasma…"),
            ("Leer cada unidad", "El sistema indica al instante si esa unidad sigue contabilizada en el almacén o si ya se descontó (despachada, transfundida, descartada…)."),
            ("Cerrar", "Resumen de diferencias: unidades leídas que no deberían estar y unidades del almacén que no se leyeron."),
        ]),
    ]},
    {"clave": "distribucion", "titulo": "Distribución", "sub": [
        s("Pedidos y despachos", 4, [
            ("Preparar despacho", "Origen y destino (de la red o externo); se leen las unidades."),
            ("Transporte", "Caja, temperatura y hora de salida, responsable."),
            ("Guía de despacho", "Formato de la entidad; archivo electrónico para destinos externos."),
        ]),
        s("Recepción", 4, [
            ("Recibir", "Lectura de unidades o importación de archivo, foto o PDF; temperatura y hora de llegada."),
            ("Reglas de ingreso", "Temperatura, tiempo, vigencia e integridad deciden si ingresa o se rechaza."),
            ("Confirmación de grupo (opcional)", "Repetir ABO/Rh, ampliable a anticuerpos."),
        ]),
        s("Devoluciones", 4, [
            ("Devolver", "Total o parcial, siempre con motivo; mismo informe dentro o fuera de la red."),
            ("Recibir devolución", "Ingresar al stock o devolver, según reglas."),
        ]),
    ]},
    {"clave": "pacientes", "titulo": "Pacientes", "sub": [
        s("Pacientes", 5, [
            ("Identificar", "Tipo y número de documento (RUN, NIP, IPE, RUN materno + correlativo, NN provisorio)."),
            ("Ficha", "Previsión, grupo histórico, anticuerpos, alertas (p. ej. requiere irradiado)."),
        ]),
        s("Peticiones", 5, [
            ("Registrar petición", "Componentes, laboratorio o procedimiento terapéutico; prioridad, diagnóstico, médico; embarazo si corresponde."),
            ("Desde HIS (habilitable)", "La petición llega sola por HL7/FHIR."),
        ]),
        s("Muestras", 5, [
            ("Toma en el servicio", "Usuario identificado, paciente identificado, número de pulsera en los tubos."),
            ("Recepción en la UMT", "Se asocia a la petición activa; si no hay, queda en espera durante su validez."),
            ("Rechazo", "Muestra que no coincide: se rechaza con causa."),
        ]),
        s("Estudio y compatibilidad", 5, [
            ("Grupo y anticuerpos del paciente", "Con grupo confirmatorio si no hay histórico."),
            ("Selección y prueba cruzada", "El sistema propone unidades compatibles."),
            ("Reserva", "Duración configurable; al vencer vuelve al stock, se re-reserva o se asigna a otro paciente."),
            ("Emergencia vital", "O− (ampliable a O+) con confirmación de usuario auditada."),
        ]),
        s("Entrega y transfusión", 5, [
            ("Entregar al servicio", "Unidad, etiqueta de compatibilidad, hora y quién retira."),
            ("Control junto a la cama", "Pulsera ↔ unidad ↔ petición; OK o NO transfundir."),
            ("Registro de la transfusión", "Inicio, control a los 15 min, término, volumen y signos vitales."),
        ]),
        s("Reacciones y hemovigilancia", 5, [
            ("Notificar reacción", "Bloquea la unidad y co-componentes si corresponde; estudio sugerido."),
            ("Clasificar", "Tipo, gravedad e imputabilidad (REM A25 F); informe para MINSAL."),
        ]),
        s("Procedimientos terapéuticos", 5, [
            ("Petición", "Aféresis terapéutica o sangría, con formulario por procedimiento."),
            ("Ejecución", "Equipo, volumen, reacciones y quién lo realiza (REM A25 H.2)."),
        ]),
    ]},
    {"clave": "datos", "titulo": "Datos", "sub": [
        s("Listados", 6, [
            ("Elegir campos y filtros", "Del catálogo permitido para tu perfil."),
            ("Ejecutar y exportar", "Cada ejecución y exportación queda auditada."),
            ("Programar envío", "Requiere publicación por el administrador."),
        ]),
        s("Reportes e indicadores", 6, [
            ("Elegir reporte", "Predefinidos, con gráficos y fórmulas versionadas."),
        ]),
        s("REM", 6, [
            ("Generar", "A11, A17, A19a y A25 por período y centro."),
            ("Exportar", "En el formato exigido, listo para subir."),
        ]),
        s(vista="core/previas/trazabilidad.html", titulo="Trazabilidad", etapa=8, procesos=[
            ("Consultar cadena", "Desde una unidad, paciente o donante: donación → pruebas → productos → movimientos → transfusión."),
            ("Trazabilidad de producto", "Origen (p. ej. de qué sangre total viene un glóbulo) y cada proceso por el que pasó: fraccionado, filtrado, irradiado, alicuotado, etiquetado, ubicado, despachado; con fecha, hora, usuario, equipo y lote de insumos. Muestra también los productos hermanos de la misma donación."),
            ("Lookback y trazabilidad inversa", "Expedientes con seguimiento."),
        ]),
    ]},
    {"clave": "admin", "titulo": "Administración", "sub": [
        s("Configuración", 0, [], url="configuracion:panel"),
        s("Entidades", 0, [], url="configuracion:entidades"),
        s("Usuarios", 0, [], url="configuracion:usuarios"),
        s("Perfiles", 0, [], url="configuracion:perfiles"),
        s("Numeración", 0, [], url="configuracion:secuencias"),
        s("Parámetros", 0, [], url="configuracion:parametros"),
        s("Catálogos", 0, [], url="configuracion:catalogos"),
        s("Auditoría", 0, [], url="auditoria:lista"),
    ]},
]


def clave_opcion(modulo, sub):
    """Clave estable de una opción, para guardar los accesos de un perfil."""
    return f"{modulo['clave']}/{slugify(sub['titulo'])}"


def modulos_con_acceso():
    """Módulos y opciones que se pueden permitir o restringir por perfil.

    Inicio lo ve todo usuario. Administración depende de tener un perfil de tipo Administrador.
    """
    return [
        {"clave": m["clave"], "titulo": m["titulo"],
         "opciones": [{"clave": clave_opcion(m, x), "titulo": x["titulo"]} for x in m["sub"]]}
        for m in MODULOS if m["clave"] not in ("inicio", "admin")
    ]


def todas_las_claves():
    claves = []
    for m in modulos_con_acceso():
        claves.append(m["clave"])
        claves += [o["clave"] for o in m["opciones"]]
    return claves
