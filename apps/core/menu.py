"""Menú del Estilo B: módulos en la barra superior y submenús horizontales por módulo.

Cada submenú lista sus procesos en el orden lógico acordado (PROPUESTA.md), siguiendo
el recorrido de la bolsa: donante → donación → análisis → producto → stock → paciente.
Un submenú con "url" ya está construido; los demás muestran sus procesos y la etapa
del plan en que se construyen."""


def s(titulo, etapa, procesos, url=None):
    return {"titulo": titulo, "etapa": etapa, "procesos": procesos, "url": url}


MODULOS = [
    {"clave": "inicio", "titulo": "Inicio", "url": "inicio", "sub": []},
    {"clave": "contacto", "titulo": "Contacto", "sub": [
        s("Campañas y colectas", 6, [
            ("Planificar la colecta", "Lugar (fijo o móvil), fecha, horario, meta de donantes y responsable."),
            ("Asociar campaña (opcional)", "Una colecta puede existir sin campaña."),
            ("Cerrar la colecta", "Donantes atendidos, aptos y rechazados; alimenta el REM (colectas móviles realizadas)."),
        ]),
        s("Convocatorias", 6, [
            ("Seleccionar donantes", "Filtros por motivo y grupo sanguíneo (p. ej. O− por stock bajo)."),
            ("Aplicar reglas", "Excluye rechazados permanentes y temporales cuyo plazo no se ha cumplido, y sin consentimiento del canal."),
            ("Enviar", "SMS, WhatsApp o correo con plantilla; queda trazado quién, a quién y con qué filtro."),
        ]),
        s("Citas", 6, [
            ("Agendar", "Por cualquier medio: teléfono, mensaje, portal del donante."),
            ("Recordar", "Recordatorio automático; el donante confirma o cancela respondiendo."),
            ("Recibir", "La cita confirmada aparece en la recepción de Donantes."),
        ]),
        s("Mensajes", 6, [
            ("Bandeja", "Estado de cada mensaje: enviado, entregado, leído, fallido."),
            ("Respuestas", "Confirmaciones y cancelaciones que actualizan la agenda."),
        ]),
    ]},
    {"clave": "donantes", "titulo": "Donantes", "sub": [
        s("Recepción", 1, [
            ("Identificar al donante", "Búsqueda por tipo y número de documento; si es nuevo, ficha de registro."),
            ("Ficha de registro", "Datos personales, identidad de género y sexo de referencia clínica, pueblo originario, país de nacimiento, contacto y consentimientos."),
            ("Verificar elegibilidad previa", "Intervalo desde la última donación y rechazos vigentes; el sistema bloquea si no cumple."),
            ("Elegir clase y tipo", "Sangre total o aféresis; altruista, reposición (paciente) o autóloga."),
        ]),
        s("Cuestionario", 1, [
            ("Responder la encuesta", "Cuestionario dinámico vigente; respuestas que rechazan generan rechazo temporal o permanente."),
            ("Consejería VIH pre", "Se marca con fecha, hora y usuario (REM A19a)."),
        ]),
        s("Examen médico", 1, [
            ("Registrar signos y hemoglobina", "Peso, presión sistólica y diastólica, pulso, temperatura, Hb; rangos según norma y sexo de referencia."),
            ("Resultado", "Apto, o rechazo con causa y duración. Al quedar apto, el sistema asigna el número de donación."),
            ("Etiqueta de cuarentena (opcional)", "Única etiqueta permitida antes del fraccionamiento."),
        ]),
        s("Extracción", 1, [
            ("Leer número de donación", "La extracción hereda el número asignado en el examen."),
            ("Registrar bolsa", "Tipo de bolsa, lote y kit; hora de inicio y término, volumen, brazo, quién extrae."),
            ("Tubos de muestra", "Se asocian a la donación para Analítica."),
        ]),
        s("Reacciones", 1, [
            ("Registrar reacción", "Durante o después de la donación; catálogo ISBT con gravedad y si requirió atención (REM A25 A.3)."),
            ("Editar post donación", "Se puede agregar o corregir después; cada cambio queda trazado."),
        ]),
        s("Universo donante", 1, [
            ("Historial", "Todas sus donaciones, resultados, rechazos, reacciones y mensajes."),
            ("Notificaciones de reactivos", "Citación, consejería post y entrega de resultado; nunca por SMS/WhatsApp."),
            ("Estudios de lookback y TRALI", "Expedientes abiertos sobre el donante."),
        ]),
    ]},
    {"clave": "analitica", "titulo": "Analítica", "sub": [
        s("Recepción de muestras", 2, [
            ("Leer tubos", "Confirma la llegada de las muestras de cada donación."),
            ("Generar pruebas", "Según el perfil de pruebas del tipo de donación (IH, serología, NAT)."),
        ]),
        s("Inmunohematología", 2, [
            ("Grupo ABO/Rh", "Manual o desde analizador; comparación con grupo histórico."),
            ("Escrutinio de anticuerpos y fenotipo", "Según configuración."),
            ("Grupo confirmatorio", "Segunda determinación; una discrepancia detiene el proceso."),
        ]),
        s("Serologías y NAT", 2, [
            ("Resultados iniciales", "Manual, archivo o analizador (ARCHITECT, Panther)."),
            ("Algoritmo de reactivos", "Inicial → duplicado → repetidamente reactiva → envío ISP; genera las repeticiones solo."),
            ("Resolución de pools NAT", "Si un pool es reactivo, pruebas individuales hasta encontrar la donación."),
        ]),
        s("Validación", 2, [
            ("Validar resultados", "Un nivel o doble validación según parámetro; las alertas del equipo bloquean."),
            ("Liberación analítica", "Con todo validado y negativo, la donación queda apta para liberar productos."),
        ]),
        s("ISP y confirmatorios", 2, [
            ("Preparar envío", "Datos para el formulario del ISP; registro de envío con fecha, hora y usuario."),
            ("Recibir resultado", "Número de registro ISP, resultado y PDF; alerta si se atrasa."),
            ("Acciones", "Descarte de productos, notificación al donante y lookback si corresponde."),
        ]),
    ]},
    {"clave": "unidades", "titulo": "Unidades", "sub": [
        s("Fraccionamiento", 3, [
            ("Seleccionar donación", "El sistema verifica que el producto pueda obtenerse de esa bolsa."),
            ("Generar productos", "GR, plasma, plaquetas, crio… cada uno con su código, volumen y vencimiento."),
            ("Etiquetar", "Etiqueta de producto (local o ISBT 128)."),
        ]),
        s("Cuarentena y liberación", 3, [
            ("Productos en cuarentena", "Esperan la liberación analítica."),
            ("Liberación automática", "Al validarse todo, pasan a Disponible sin intervención; queda trazado."),
            ("Bloqueos", "Por resultado reactivo, discrepancia o alerta; solo una regla los levanta."),
        ]),
        s("Modificaciones", 3, [
            ("Elegir proceso permitido", "Irradiar, leucorreducir, lavar, alicuotar, pool… según el catálogo del producto."),
            ("Crear producto nuevo", "Nuevo código, sin perder la trazabilidad del origen; se reetiqueta."),
        ]),
        s("Control de calidad", 3, [
            ("Seleccionar muestra", "Según frecuencia configurada por producto (habilitable)."),
            ("Registrar parámetros", "Resultado frente a lo esperado; desviaciones con plan de acción."),
        ]),
        s("Descartes", 3, [
            ("Descartar producto", "Causa del catálogo (reactiva, vencimiento, cadena de frío, etc.; REM C.1/C.2)."),
        ]),
    ]},
    {"clave": "stock", "titulo": "Stock", "sub": [
        s("Existencias", 4, [
            ("Ver stock", "Por producto, grupo y estado, con semáforo óptimo / bajo / crítico."),
            ("Alertas", "Stock bajo o crítico y vencimientos próximos por familia."),
        ]),
        s("Ubicaciones", 4, [
            ("Ubicar unidad", "Equipo y posición (opcional)."),
            ("Mover", "Cambio de posición trazado."),
        ]),
        s("Temperaturas", 4, [
            ("Lecturas", "Desde sensores o registro manual por equipo."),
            ("Alarmas", "Fuera de rango o sin señal; bloqueo de unidades por regla; cierre con causa y acción."),
        ]),
        s("Inventario físico", 4, [
            ("Elegir familia", "Glóbulos rojos, plaquetas, plasma…"),
            ("Leer unidades", "Franja de lectura con OK o error al instante; diferencias al cierre."),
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
        s("Trazabilidad", 8, [
            ("Consultar cadena", "Desde una unidad, paciente o donante: donación → pruebas → productos → movimientos → transfusión."),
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
