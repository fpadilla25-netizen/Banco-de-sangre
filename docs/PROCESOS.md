# Procesos por módulo y submenú

Orden lógico de cada submenú, según el recorrido de la bolsa y lo acordado en PROPUESTA.md. Fuente: `apps/core/menu.py` (el sistema muestra lo mismo en cada submenú).

## Contacto

### Campañas y colectas _(etapa 6)_

1. **Planificar la colecta:** Lugar (fijo o móvil), fecha, horario, meta de donantes y responsable.
2. **Asociar campaña (opcional):** Una colecta puede existir sin campaña.
3. **Cerrar la colecta:** Donantes atendidos, aptos y rechazados; alimenta el REM (colectas móviles realizadas).

### Convocatorias _(etapa 6)_

1. **Seleccionar donantes:** Filtros por motivo y grupo sanguíneo (p. ej. O− por stock bajo).
2. **Aplicar reglas:** Excluye rechazados permanentes y temporales cuyo plazo no se ha cumplido, y sin consentimiento del canal.
3. **Enviar:** SMS, WhatsApp o correo con plantilla; queda trazado quién, a quién y con qué filtro.

### Citas _(etapa 6)_

1. **Agendar:** Por cualquier medio: teléfono, mensaje, portal del donante.
2. **Recordar:** Recordatorio automático; el donante confirma o cancela respondiendo.
3. **Recibir:** La cita confirmada aparece en la recepción de Donantes.

### Mensajes _(etapa 6)_

1. **Bandeja:** Estado de cada mensaje: enviado, entregado, leído, fallido.
2. **Respuestas:** Confirmaciones y cancelaciones que actualizan la agenda.

## Donantes

### Recepción _(etapa 1)_

1. **Identificar al donante:** Búsqueda por tipo y número de documento; si es nuevo, ficha de registro.
2. **Ficha de registro:** Datos personales, identidad de género y sexo de referencia clínica, pueblo originario, país de nacimiento, contacto y consentimientos.
3. **Verificar elegibilidad previa:** Intervalo desde la última donación y rechazos vigentes; el sistema bloquea si no cumple.
4. **Elegir clase y tipo:** Sangre total o aféresis; altruista, reposición (paciente) o autóloga.

### Cuestionario _(etapa 1)_

1. **Responder la encuesta:** Cuestionario dinámico vigente; respuestas que rechazan generan rechazo temporal o permanente.
2. **Consejería VIH pre:** Se marca con fecha, hora y usuario (REM A19a).

### Examen médico _(etapa 1)_

1. **Registrar signos y hemoglobina:** Peso, presión sistólica y diastólica, pulso, temperatura, Hb; rangos según norma y sexo de referencia.
2. **Resultado:** Apto, o rechazo con causa y duración. Al quedar apto, el sistema asigna el número de donación.
3. **Etiqueta de cuarentena (opcional):** Única etiqueta permitida antes del fraccionamiento.

### Extracción _(etapa 1)_

1. **Leer número de donación:** La extracción hereda el número asignado en el examen.
2. **Registrar bolsa:** Tipo de bolsa, lote y kit; hora de inicio y término, volumen, brazo, quién extrae.
3. **Tubos de muestra:** Se asocian a la donación para Analítica.

### Reacciones _(etapa 1)_

1. **Registrar reacción:** Durante o después de la donación; catálogo ISBT con gravedad y si requirió atención (REM A25 A.3).
2. **Editar post donación:** Se puede agregar o corregir después; cada cambio queda trazado.

### Universo donante _(etapa 1)_

1. **Historial:** Todas sus donaciones, resultados, rechazos, reacciones y mensajes.
2. **Notificaciones de reactivos:** Citación, consejería post y entrega de resultado; nunca por SMS/WhatsApp.
3. **Estudios de lookback y TRALI:** Expedientes abiertos sobre el donante.

## Analítica

### Recepción de muestras _(etapa 2)_

1. **Leer tubos:** Confirma la llegada de las muestras de cada donación.
2. **Generar pruebas:** Según el perfil de pruebas del tipo de donación (IH, serología, NAT).

### Inmunohematología _(etapa 2)_

1. **Grupo ABO/Rh:** Manual o desde analizador; comparación con grupo histórico.
2. **Escrutinio de anticuerpos y fenotipo:** Según configuración.
3. **Grupo confirmatorio:** Segunda determinación; una discrepancia detiene el proceso.

### Serologías y NAT _(etapa 2)_

1. **Resultados iniciales:** Manual, archivo o analizador (ARCHITECT, Panther).
2. **Algoritmo de reactivos:** Inicial → duplicado → repetidamente reactiva → envío ISP; genera las repeticiones solo.
3. **Resolución de pools NAT:** Si un pool es reactivo, pruebas individuales hasta encontrar la donación.

### Validación _(etapa 2)_

1. **Validar resultados:** Un nivel o doble validación según parámetro; las alertas del equipo bloquean.
2. **Liberación analítica:** Con todo validado y negativo, la donación queda apta para liberar productos.

### ISP y confirmatorios _(etapa 2)_

1. **Preparar envío:** Datos para el formulario del ISP; registro de envío con fecha, hora y usuario.
2. **Recibir resultado:** Número de registro ISP, resultado y PDF; alerta si se atrasa.
3. **Acciones:** Descarte de productos, notificación al donante y lookback si corresponde.

## Unidades

### Fraccionamiento _(etapa 3)_

1. **Seleccionar donación:** El sistema verifica que el producto pueda obtenerse de esa bolsa.
2. **Generar productos:** GR, plasma, plaquetas, crio… cada uno con su código, volumen y vencimiento.
3. **Etiquetar:** Etiqueta de producto (local o ISBT 128).

### Cuarentena y liberación _(etapa 3)_

1. **Productos en cuarentena:** Esperan la liberación analítica.
2. **Liberación automática:** Al validarse todo, pasan a Disponible sin intervención; queda trazado.
3. **Bloqueos:** Por resultado reactivo, discrepancia o alerta; solo una regla los levanta.

### Modificaciones _(etapa 3)_

1. **Elegir proceso permitido:** Irradiar, leucorreducir, lavar, alicuotar, pool… según el catálogo del producto.
2. **Crear producto nuevo:** Nuevo código, sin perder la trazabilidad del origen; se reetiqueta.

### Control de calidad _(etapa 3)_

1. **Seleccionar muestra:** Según frecuencia configurada por producto (habilitable).
2. **Registrar parámetros:** Resultado frente a lo esperado; desviaciones con plan de acción.

### Descartes _(etapa 3)_

1. **Descartar producto:** Causa del catálogo (reactiva, vencimiento, cadena de frío, etc.; REM C.1/C.2).

## Stock

### Existencias _(etapa 4)_

1. **Ver stock:** Por producto, grupo y estado, con semáforo óptimo / bajo / crítico.
2. **Alertas:** Stock bajo o crítico y vencimientos próximos por familia.

### Ubicaciones _(etapa 4)_

1. **Ubicar unidad:** Equipo y posición (opcional).
2. **Mover:** Cambio de posición trazado.

### Temperaturas _(etapa 4)_

1. **Lecturas:** Desde sensores o registro manual por equipo.
2. **Alarmas:** Fuera de rango o sin señal; bloqueo de unidades por regla; cierre con causa y acción.

### Inventario físico _(etapa 4)_

1. **Elegir familia:** Glóbulos rojos, plaquetas, plasma…
2. **Leer unidades:** Franja de lectura con OK o error al instante; diferencias al cierre.

## Distribución

### Pedidos y despachos _(etapa 4)_

1. **Preparar despacho:** Origen y destino (de la red o externo); se leen las unidades.
2. **Transporte:** Caja, temperatura y hora de salida, responsable.
3. **Guía de despacho:** Formato de la entidad; archivo electrónico para destinos externos.

### Recepción _(etapa 4)_

1. **Recibir:** Lectura de unidades o importación de archivo, foto o PDF; temperatura y hora de llegada.
2. **Reglas de ingreso:** Temperatura, tiempo, vigencia e integridad deciden si ingresa o se rechaza.
3. **Confirmación de grupo (opcional):** Repetir ABO/Rh, ampliable a anticuerpos.

### Devoluciones _(etapa 4)_

1. **Devolver:** Total o parcial, siempre con motivo; mismo informe dentro o fuera de la red.
2. **Recibir devolución:** Ingresar al stock o devolver, según reglas.

## Pacientes

### Pacientes _(etapa 5)_

1. **Identificar:** Tipo y número de documento (RUN, NIP, IPE, RUN materno + correlativo, NN provisorio).
2. **Ficha:** Previsión, grupo histórico, anticuerpos, alertas (p. ej. requiere irradiado).

### Peticiones _(etapa 5)_

1. **Registrar petición:** Componentes, laboratorio o procedimiento terapéutico; prioridad, diagnóstico, médico; embarazo si corresponde.
2. **Desde HIS (habilitable):** La petición llega sola por HL7/FHIR.

### Muestras _(etapa 5)_

1. **Toma en el servicio:** Usuario identificado, paciente identificado, número de pulsera en los tubos.
2. **Recepción en la UMT:** Se asocia a la petición activa; si no hay, queda en espera durante su validez.
3. **Rechazo:** Muestra que no coincide: se rechaza con causa.

### Estudio y compatibilidad _(etapa 5)_

1. **Grupo y anticuerpos del paciente:** Con grupo confirmatorio si no hay histórico.
2. **Selección y prueba cruzada:** El sistema propone unidades compatibles.
3. **Reserva:** Duración configurable; al vencer vuelve al stock, se re-reserva o se asigna a otro paciente.
4. **Emergencia vital:** O− (ampliable a O+) con confirmación de usuario auditada.

### Entrega y transfusión _(etapa 5)_

1. **Entregar al servicio:** Unidad, etiqueta de compatibilidad, hora y quién retira.
2. **Control junto a la cama:** Pulsera ↔ unidad ↔ petición; OK o NO transfundir.
3. **Registro de la transfusión:** Inicio, control a los 15 min, término, volumen y signos vitales.

### Reacciones y hemovigilancia _(etapa 5)_

1. **Notificar reacción:** Bloquea la unidad y co-componentes si corresponde; estudio sugerido.
2. **Clasificar:** Tipo, gravedad e imputabilidad (REM A25 F); informe para MINSAL.

### Procedimientos terapéuticos _(etapa 5)_

1. **Petición:** Aféresis terapéutica o sangría, con formulario por procedimiento.
2. **Ejecución:** Equipo, volumen, reacciones y quién lo realiza (REM A25 H.2).

## Datos

### Listados _(etapa 6)_

1. **Elegir campos y filtros:** Del catálogo permitido para tu perfil.
2. **Ejecutar y exportar:** Cada ejecución y exportación queda auditada.
3. **Programar envío:** Requiere publicación por el administrador.

### Reportes e indicadores _(etapa 6)_

1. **Elegir reporte:** Predefinidos, con gráficos y fórmulas versionadas.

### REM _(etapa 6)_

1. **Generar:** A11, A17, A19a y A25 por período y centro.
2. **Exportar:** En el formato exigido, listo para subir.

### Trazabilidad _(etapa 8)_

1. **Consultar cadena:** Desde una unidad, paciente o donante: donación → pruebas → productos → movimientos → transfusión.
2. **Lookback y trazabilidad inversa:** Expedientes con seguimiento.
