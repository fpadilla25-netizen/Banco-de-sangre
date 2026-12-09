# Procesos por módulo y submenú

Orden lógico de cada submenú, según el recorrido de la bolsa y lo acordado en PROPUESTA.md. Fuente: `apps/core/menu.py` (el sistema muestra lo mismo en cada submenú).

## Contacto

### Convocatoria _(etapa 6)_

1. **Definir filtros:** Motivo, grupo y Rh, sexo, edad, fecha de última donación, tipo de donante, comuna o lugar, y canal con consentimiento. Se combinan todos.
2. **Reglas automáticas:** El sistema excluye a quienes no pueden donar: rechazos permanentes, rechazos temporales no cumplidos, intervalo desde la última donación y sin consentimiento del canal.
3. **Revisar donantes que cumplen:** Vista previa con el total y la lista; se puede quitar a alguien con motivo.
4. **¿Crear como colecta?:** Si se marca sí, se crea la colecta en el lugar convocado: dirección, fecha, horario, meta de donantes y responsable.
5. **Invitar:** SMS, WhatsApp o correo con plantilla; nunca se envían resultados. Queda trazado quién, a quién y con qué filtros.
6. **Seguimiento:** Respuestas, confirmaciones y cancelaciones, citas agendadas y asistencia real; al cerrar la colecta, aptos y rechazados (REM).

## Donantes

### Registro de donación _(etapa 1)_

1. **Buscar al donante:** Por tipo y número de documento (RUN, pasaporte, NIP, IPE u otro). Si no existe, se abre su ficha de registro.
2. **Ficha de registro (si es nuevo o hay que actualizarla):** Datos personales, identidad de género y sexo de referencia clínica, pueblo originario, país de nacimiento, contacto y consentimientos por canal.
3. **Registrar la asistencia:** Fecha y hora de llegada (propuestas por el sistema), y por qué viene: clase (sangre total o aféresis) y tipo (altruista, reposición con su paciente, autóloga, plasma convaleciente). Si vino por una convocatoria o colecta, se asocia.
4. **Verificar elegibilidad:** Intervalo desde su última donación y rechazos vigentes; si no cumple, el sistema no deja continuar y muestra el motivo.
5. **Cuestionario:** Encuesta dinámica vigente y consejería VIH pre (REM A19a); una respuesta que rechaza genera el rechazo.
6. **Examen médico:** Peso, presión sistólica y diastólica, pulso, temperatura y Hb; apto o rechazo con causa y duración.
7. **Número de donación:** Se asigna recién al quedar apto. Etiqueta de cuarentena opcional.
8. **Extracción:** Hereda el número; bolsa o kit usado (con lote), horas, volumen, brazo, quién extrae y tubos de muestra.
9. **Al grabar la extracción (automático):** El sistema crea dos cosas con el número de donación: el producto base en stock, en estado En cuarentena, y el perfil analítico con sus pruebas, que llega directo a Analítica. Ambos los define la configuración de la bolsa o el kit.
10. **Reacciones adversas:** Durante o después de la donación, con su clasificación (REM A25 A.3); editables después, con traza.

### Búsqueda de información _(etapa 1)_

1. **Buscar:** Por tipo y número de documento, nombre y apellidos, número de donante o número de donación.
2. **Ficha del donante:** Datos, grupo, estado (apto, rechazo temporal o permanente) y consentimientos.
3. **Historial:** Cada asistencia y donación con sus resultados, productos generados y destino, rechazos, reacciones y mensajes.
4. **Notificaciones y estudios:** Resultados reactivos, consejería post, lookback y estudios TRALI abiertos sobre el donante.

## Analítica

### Analítica _(etapa 2)_

1. **Bandeja de trabajo:** Los perfiles analíticos llegan solos desde la extracción. Se filtra por sección: inmunohematología, serología o NAT (y por estado, fecha o colecta).
2. **Recepción de tubos (habilitable):** Solo si se quiere controlar que llegaron a laboratorio los tubos enviados desde recolección (p. ej. 5 y no 8). Si no está habilitada, se omite.
3. **Ingresar resultados:** Manual, archivo o analizador; grupo ABO/Rh, anticuerpos y fenotipo, serologías y NAT.
4. **Algoritmo de reactivos:** Inicial → duplicado → repetidamente reactiva → envío ISP; las repeticiones se generan solas. Resolución de pools NAT.
5. **Validación:** Un nivel o doble validación según parámetro; grupo confirmatorio; una discrepancia o alerta del equipo detiene el proceso.
6. **Liberación analítica:** Con todo validado y negativo, el producto base sale de cuarentena según las reglas.
7. **ISP y confirmatorios:** Envío y vuelta de resultados trazados; descarte, notificación al donante y lookback si corresponde.

### Buscar información _(etapa 2)_

1. **Elegir modo:** Por unidad o por lote.
2. **Por unidad:** Se lee (pistolea) el tubo o se digita el número; aparece el perfil analítico completo.
3. **Cabecera:** Número de donación, donante, clase y tipo de donación, fecha de muestra, grupo y si ya está clasificada, y estado general del perfil.
4. **Detalle de pruebas:** Cada prueba con su resultado, si está validada o no (quién y cuándo), y las repeticiones generadas por el algoritmo.
5. **Por lote:** Rango de fechas de muestra (del día A al día B) o rango de correlativos (p. ej. del 01 al 010); lista con el estado de cada perfil y acceso a su detalle.

## Unidades

### Fraccionamiento _(etapa 3)_

1. **Seleccionar el producto base:** Creado al grabar la extracción; el sistema verifica que los componentes puedan obtenerse de esa bolsa o kit.
2. **Generar componentes:** GR, plasma, plaquetas, crio… cada uno con su código, volumen y vencimiento, heredando la cuarentena y el número de donación.
3. **Etiquetar:** Etiqueta de producto (local o ISBT 128).

### Modificaciones _(etapa 3)_

1. **Elegir proceso permitido:** Irradiar, leucorreducir, lavar, alicuotar, pool… según el catálogo del producto.
2. **Crear producto nuevo:** Nuevo código, sin perder la trazabilidad del origen; se reetiqueta.

### Control de calidad _(etapa 3 — habilitable)_

1. **Seleccionar muestra:** El sistema elige componentes según la frecuencia configurada por producto (p. ej. 1% de la producción, con un mínimo mensual).
2. **Registrar parámetros:** Volumen, hemoglobina, leucocitos residuales, recuento de plaquetas, factor VIII, esterilidad, etc., según el producto.
3. **Evaluar:** Cumple o no cumple frente a lo esperado; una desviación abre un plan de acción. Indicadores para acreditación.

### Descartes _(etapa 3)_

1. **Descartar producto:** Causa del catálogo (reactiva, vencimiento, cadena de frío, etc.; REM C.1/C.2).

## Stock

### Existencias _(etapa 4)_

1. **Ver el stock del momento:** Solo lo que está contabilizado en el almacén de tu centro; lo despachado a una UMT o centro externo ya no se cuenta aquí, pero conserva su información y trazabilidad.
2. **Filtrar:** Por cualquier estado definido (disponible, en cuarentena, pendiente de validar, reservada a un paciente, entregada para transfundir, vencida, bloqueada…), y por producto, familia, grupo y Rh.
3. **Semáforo y alertas:** Óptimo, bajo o crítico por grupo y producto; vencimientos próximos por familia.
4. **Ficha de la unidad:** Al abrir una unidad: su estado, producto, grupo, vencimiento, ubicación (equipo y posición) y temperatura del equipo donde está, con su historial completo.

### Inventario físico _(etapa 4)_

1. **Elegir la familia:** Glóbulos rojos, plaquetas, plasma…
2. **Leer cada unidad:** El sistema indica al instante si esa unidad sigue contabilizada en el almacén o si ya se descontó (despachada, transfundida, descartada…).
3. **Cerrar:** Resumen de diferencias: unidades leídas que no deberían estar y unidades del almacén que no se leyeron.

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
