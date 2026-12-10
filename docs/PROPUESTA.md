# Sistema de gestión de banco de sangre: propuesta inicial

_Borrador v4 para revisar con Felipe (8 de diciembre de 2026)._

## 1. Objetivo

Registrar y seguir cada unidad de sangre "de vena a vena": desde que el donante llega hasta que el componente se transfunde a un paciente (o se descarta), con control de inventario por grupo, componente y vencimiento.

## 2. Referencia: cómo organiza e-Delphyn sus módulos

Usamos e-Delphyn (GPI / Hemasoft) solo como referencia de **cómo se reparten los procesos**, a partir de su información pública. El diseño, los nombres internos y el código de este sistema son propios.

Lo que muestran las fuentes públicas:

- **Dos grandes bloques**: *Gestión de donantes y donaciones* (banco de sangre) y *Gestión transfusional* (servicio de transfusión del hospital).
- **Banco de sangre** (manual Delphyn 7.2, Bogotá): menú **Donantes** con Consulta por donante (historial de ofrecimientos: aceptado, diferido o rechazado y su causa), Registro de donantes recibidos (encuesta, examen médico, extracción), Resultados por donación, **Fraccionamiento** (por donación, en bloque, incidencias, terminar), **Laboratorio** (resultados de serología e inmunohematología, listas de trabajo manuales, **Validación** por rango de unidades), **Impresión de etiquetas** por producto, y menú **Distribución** (envíos a otras instituciones).
- **Resumen FDA (e-Delphyn Donor v11.2)**: módulo Banco de Sangre (donantes, diferimientos, fusión de duplicados, cuestionario, flebotomía, búsqueda por fenotipo, pruebas con reglas de decisión, procesamiento, inventario, cuarentena, *lookback*, distribución, donaciones autólogas y dirigidas), módulo **Usuarios** (perfiles, centros, bitácora por usuario) y módulo **Configuración** (adaptar términos y listas).
- **Folleto 2024**: módulos Donation Management, Transfusion Management, BedSide, Stock Manager, Quality Records, DonorPortal y BI; y un módulo de **Administración** con usuarios y permisos por función, reglas de selección de componentes (ABO, fenotipo, anticuerpos), umbrales mínimos y máximos de stock, y hemovigilancia.

## 3. Principio central: un solo universo, de vena a vena

A diferencia de e-Delphyn, que separa *Donación* y *Transfusión* en productos distintos, aquí **todo es un único sistema con una sola base de datos**. La bolsa de sangre es el eje: desde que se genera hasta que llega al paciente, cada acción queda registrada sobre la misma unidad. Así, desde cualquier pantalla se puede ver toda su historia:

> **Donante → ofrecimiento y examen → extracción (bolsa) → componentes → resultados de laboratorio → validación y etiqueta → stock → despacho → asignación al paciente → transfusión → reacciones**

Y en sentido inverso: desde un paciente se llega a cada bolsa que recibió y a su donante (necesario para hemovigilancia y *lookback*).

## 4. Módulos

Siete módulos definidos por Felipe, más **Explotación de datos** y **Administración**. Todos trabajan sobre la misma base de datos y la misma unidad. Los permisos por rol definen quién puede hacer cada acción.

| # | Módulo | Qué cubre | Estados que maneja |
|---|--------|-----------|--------------------|
| 1 | **Contacto** | Captación y relación con donantes: campañas, citas, llamados, recordatorios, avisos de resultados. | — |
| 2 | **Donantes** | Ficha del donante y atención del día: examen médico (la encuesta se aplica dentro del examen), decisión apto/diferido y, si es apto, extracción de la bolsa. | Extraída |
| 3 | **Analítica** | Pruebas de laboratorio de cada donación y validación de resultados. | En cuarentena |
| 4 | **Gestión de unidades** | Fraccionamiento, etiquetado, liberación, bloqueo, descarte y ficha de trazabilidad de cada bolsa y componente. | Disponible / Bloqueada / Descartada |
| 5 | **Stock** | Inventario por grupo, componente, estado, ubicación y vencimiento; alertas. Muestra el estado de cada producto, incluidas las reservas hechas en la UMT. | (consulta) |
| 6 | **Distribución** | Pedidos de hospitales y servicios, despachos, devoluciones y cadena de frío. | Despachada / Devuelta |
| 7 | **Pacientes** | Proceso de la **UMT** (Unidad de Medicina Transfusional) que atiende pacientes: ficha del paciente, solicitudes, estudio de compatibilidad del producto en stock con el paciente, reserva, transfusión y reacciones. | Reservada / Transfundida |
| 8 | **Explotación de datos** | Listados y estadísticas de todo lo que el sistema registra, con múltiples filtros combinables (fecha, entidad, grupo, componente, estado, causa, usuario, etc.) y exportación. Incluye la consulta de auditoría. | — |
| T | **Administración** | Entidades, usuarios, roles, reglas, umbrales y listas configurables (transversal). | — |

> **Analítica** = laboratorio (pruebas de la sangre donada). **Contacto** = captación y comunicación con donantes. _(Confirmado por Felipe, 8-dic-2026.)_

### Varias entidades en una sola base

El sistema es **multi-entidad**: una única gran base de datos a la que se conectan uno o muchos bancos de sangre, UMT y hospitales. Las entidades se agregan de forma dinámica desde Administración, sin instalar nada nuevo (mínimo 1, máximo lo que permitan los recursos). Cada registro pertenece a una entidad; cada usuario ve y opera según su entidad y su rol, y la trazabilidad de una bolsa se mantiene aunque pase de una entidad a otra.

### Estados de una unidad (aprobados)

| Estado | Qué significa | Puede pasar a |
|--------|---------------|---------------|
| **Extraída** | Bolsa recién obtenida del donante, aún sin fraccionar. | En cuarentena |
| **En cuarentena** | Estado normal de toda unidad nueva mientras espera que la analítica esté completa y validada. Existe físicamente, pero no se puede usar. | Pendiente de validar / Bloqueada / Descartada |
| **Pendiente de validar** | Ya tiene resultados, pero aún no están todos validados. Sigue sin poder usarse. _(agregado 09-12-2026)_ | Disponible / Bloqueada / Descartada |
| **Pendiente de etiqueta** | Analítica validada, pero aún sin su etiqueta final (p. ej. tras fraccionar o modificar). _(agregado 09-12-2026)_ | Disponible / Bloqueada / Descartada |
| **Disponible** | Analítica validada y etiqueta final; se puede despachar o reservar. | Reservada / Despachada / Bloqueada / Descartada |
| **Bloqueada** | Unidad retenida por un motivo puntual que se debe investigar: el donante resultó reactivo en una donación posterior (*lookback*), falla de temperatura del equipo donde estaba, alerta de un lote de bolsas, reacción en un paciente con otro componente del mismo donante. | Disponible (si se aclara) / Descartada |
| **Reservada** | Asignada a un paciente por la UMT tras el estudio de compatibilidad. | Entregada para transfundir / Disponible (si se libera la reserva) |
| **Entregada para transfundir** | Retirada por el servicio clínico para transfundir a su paciente (hora y quién retira). _(agregado 09-12-2026)_ | Transfundida / Devuelta |
| **Vencida** | Superó su fecha de vencimiento sin usarse; el sistema la marca sola y no permite usarla. _(agregado 09-12-2026)_ | Descartada (causa vencimiento, REM C.1/C.2) |
| **Despachada** | Enviada a otra entidad o servicio (en tránsito). Si el destino es una entidad del sistema, al confirmar la recepción entra a su stock. | Disponible (en la entidad de destino) / Devuelta / Transfundida |
| **Devuelta** | Unidad despachada que vuelve sin usarse. Se evalúa (tiempo fuera, temperatura, integridad) antes de decidir. | Disponible / Descartada |
| **Transfundida** | Administrada a un paciente. Estado final. | — |
| **Descartada** | Eliminada con causa registrada (vencimiento, analítica reactiva, rotura, etc.). Estado final. | — |

### Modelo de datos (resumen)

`Donante` → `Atención` → `Donación (bolsa)` → `Componente` ← `ResultadoAnalítica`
`Componente` → `Reserva` ← `Solicitud` ← `Paciente`
`Componente` → `Despacho` / `Transfusión` → `ReacciónTransfusional`
`Campaña`, `Cita`, `Contacto` → `Donante`
`EventoUnidad` (cada cambio de estado, con usuario y fecha) alimenta la trazabilidad y la auditoría.

## 5. Funcionalidades por módulo

### 1. Contacto
- **Convocatorias** (base del módulo): invitar a donantes a venir, con un motivo (bajo stock, recordatorio de donación periódica, colecta, etc.).
- **Filtros de convocatoria:** motivo, grupo sanguíneo, entidad, fecha de última donación, etc. Ejemplo: motivo "bajo stock" + grupo "O negativo" → lista de donantes de ese grupo que pueden donar.
- **Regla:** nunca se convoca a un donante rechazado, salvo que su rechazo sea **temporal** y la fecha de término ya se haya cumplido el día al que se le invita.
- **Canales:** correo, SMS y WhatsApp (a través de un proveedor de mensajería) y llamada telefónica (se registra el resultado). Todos los canales disponibles.
- Registro de cada contacto (fecha, canal, motivo, respuesta) y preferencias y consentimiento del donante.
- **Colectas (campañas extramuros):** registrar lugar, fecha, meta y resultado de cada colecta fuera del banco; cada bolsa indica en qué colecta se obtuvo.
- Citas: los donantes pueden agendar por todos los medios (por teléfono, presencial y por internet).
- **Aviso de resultados reactivos y consejería:** se gestiona desde el universo del donante (citación, aviso, consejería y derivación quedan en su ficha, con todas sus gestiones a mano).

**Requisitos para activar cada canal** (cada entidad los configura en Administración):

| Canal | Qué se necesita |
|-------|-----------------|
| Correo | Cuenta en un servicio de envío (p. ej. Amazon SES, SendGrid) y un dominio propio verificado (registros SPF/DKIM). |
| SMS | Contrato con un proveedor (Twilio o uno local), credenciales de API y saldo; remitente o número registrado. |
| WhatsApp | Cuenta de WhatsApp Business API (Meta directo o vía proveedor), empresa verificada en Meta, número dedicado y plantillas de mensaje aprobadas para los mensajes que inicia el banco. |
| Llamada | Ninguno técnico; el operador registra el resultado en el sistema. |
| Todos | Consentimiento del donante para ser contactado por ese canal. |

### 2. Donantes
- Buscar o registrar donante por documento de identidad: **RUT** como principal, y también pasaporte u otros documentos (tipo de documento + número + país emisor). Además nombre, fecha de nacimiento, contacto y grupo ABO/Rh conocido.
- Detectar y fusionar fichas duplicadas.
- **Cuestionario dinámico** (configurable en Administración): crear y versionar preguntas; definir tipos de respuesta (sí/no, opciones, número, texto, fecha); asociar respuestas a un **rechazo** (temporal con duración, o permanente, con su causa); y usar **preguntas condicionales** que se abren según la respuesta anterior. Cada encuesta respondida queda guardada con la versión del cuestionario usada.
- Ficha del donante: datos, historial de ofrecimientos y donaciones, diferimientos, resultados anteriores, contactos.
- Atención del día: ingreso, cuestionario dinámico (dentro del examen médico), examen médico, decisión apto / diferido temporal / diferido permanente con causa.
- **Clase de donación** (define qué productos se obtienen):
  - **Sangre total:** se fracciona en Gestión de unidades (glóbulos rojos, plasma, plaquetas, crioprecipitado).
  - **Aféresis**, catálogo configurable de tipos y de los productos que genera cada uno. Tipos iniciales: plaquetoféresis (simple, doble o triple), plasmaféresis, eritroaféresis (doble glóbulos rojos), aféresis multicomponente (p. ej. plaquetas + plasma o plaquetas + glóbulos rojos) y granulocitoféresis. Las células progenitoras hematopoyéticas quedan fuera del alcance inicial.
- **Tipo de donación** (define el destino de los productos):
  - **Altruista / voluntaria:** una vez validados, los productos pasan al almacén de la entidad que registró la donación.
  - **Reposición:** se registra el **paciente** por el que viene a donar; los productos quedan **reservados** para ese paciente en el almacén desde la validación, a la espera de la transfusión. Si el paciente no los usa o no los usará, la reserva se puede quitar desde la solicitud de componentes (Pacientes) o con una utilidad en Stock; el producto vuelve a Disponible **sin perder la trazabilidad ni la marca de que viene de una donación de reposición** (y para qué paciente).
  - **Autóloga:** los productos quedan reservados para el mismo donante.
- **Examen médico parametrizable:** incluye todo lo que exija la normativa y la seguridad de los profesionales: como mínimo peso, presión **sistólica y diastólica**, pulso, hemoglobina (o hematocrito) y temperatura. Desde Administración se pueden agregar parámetros y configurar para cada uno los **rangos de aceptación o rechazo** (y la duración del rechazo temporal). El sistema sugiere la decisión según esos rangos y el profesional la confirma.
- **Número de donación:** se asigna **solo cuando el donante aprueba el examen médico** (queda apto), nunca antes. Los diferidos no generan número de donación; su atención queda registrada en la ficha del donante.
- **Extracción**, con los datos que exige la normativa chilena (NGT N°212/2021 y Guía de Buenas Prácticas de Colecta 2024) más los operativos:
  - Número de donación, que se vincula al donante antes de la punción y se verifica después de ella.
  - **Lote de la bolsa** (obligatorio, en sistema y ficha) y tipo y marca de bolsa.
  - Aféresis: **equipo, kit descartable y lote**, soluciones y anticoagulante utilizados (tipo, lote y volumen), y volúmenes procesado y colectado.
  - Flebotomista u operador de aféresis, hora de extracción y duración, volumen o peso (con mínimos y máximos por marca de bolsa) y agitador utilizado.
  - Donaciones no terminadas y su causa, reacciones adversas y su manejo, incidentes de la colecta, fallas de equipos y defectos de bolsas (no conformidad).
  - Registro de la sesión: lugar, fecha, donantes atendidos, diferidos y motivos.
- **Extracción hereda el número de donación** asignado al quedar apto en el examen médico (identificador en bolsa madre, satélites y tubos, como exige la norma). En la extracción **no** hay etiquetas de producto. Nunca se reetiqueta, y los números no usados se controlan.
- Reacciones adversas del donante e incidencias de extracción.
- Cálculo automático de la próxima fecha en que puede donar, según **sexo y clase/tipo de donación**. Los intervalos (y máximos anuales) parten con los valores de la normativa vigente del país (Chile: MINSAL) y son editables en Administración.

### 3. Analítica
- **Tres pilares de pruebas** (catálogo configurable por entidad):
  1. **Inmunohematología:** grupo ABO (directo e inverso) y Rh(D), **grupo confirmatorio**, anticuerpos irregulares y fenotipo.
  2. **Serologías:** VIH, hepatitis B, hepatitis C, sífilis, Chagas y HTLV I/II.
  3. **NAT** (biología molecular), opcional según la entidad, incluido el manejo de *pools* y la resolución individual.
- **Origen de resultados:** registro manual o desde analizadores del mercado (ver *Conexiones*, punto aparte).
- Recepción de muestras por número de donación y listas de trabajo por técnica y equipo.
- **Algoritmos de repetición configurables por prueba**: un test inicial genera automáticamente nuevas pruebas según su resultado. Algoritmo base (estándar internacional, Guía del Consejo de Europa):
  1. **Reactivo inicial** → la donación queda bloqueada y se generan **2 repeticiones (duplicado)** con la misma técnica (muestra del tubo piloto y de la bolsa).
  2. Si **ambas** repeticiones son no reactivas → la prueba se informa como no reactiva.
  3. Si **alguna** repetición es reactiva → **repetidamente reactiva**: la donación y todos sus componentes se descartan (no se usan) y se genera la **prueba confirmatoria** (interna o externa, p. ej. envío al ISP), con seguimiento del envío.
  4. **Confirmado positivo** → diferimiento del donante, aviso y consejería en su ficha, y ***lookback*** de donaciones anteriores (bloqueo de unidades en stock y aviso a la UMT u hospital de los receptores).
  5. Confirmado negativo o indeterminado → según la regla configurada (p. ej. diferimiento temporal y control).
  El número de repeticiones, las pruebas confirmatorias y las acciones de cada paso son parametrizables, para ajustarlos a la normativa vigente.
- **Grupo confirmatorio:** el grupo ABO/Rh se determina dos veces (grupo y grupo confirmatorio) y debe coincidir entre sí y con el grupo histórico del donante. **Cualquier discrepancia detiene el proceso** de la donación hasta resolverse.
- **Validación:** un nivel por defecto; opción de **doble validación** configurable por entidad o por prueba.
- Las pruebas pretransfusionales de **pacientes** no están aquí: se registran en Pacientes (UMT).

### 4. Gestión de unidades
- **Catálogo de productos configurable** (se crean según las necesidades de cada entidad): código, descripción, características (volumen, temperatura de almacenamiento, regla de vencimiento, etc.), de qué productos o bolsas puede obtenerse y **en qué procesos de modificación se puede usar** (cuáles sí y cuáles no).
- **Fraccionamiento** por donación o en bloque: registro del equipo (centrífuga, extractor), programa usado y **tiempo entre extracción y fraccionamiento**. El sistema **controla que cada producto se pueda obtener desde el tipo de bolsa registrado en la extracción** (y dentro del tiempo permitido). Incidencias de fraccionamiento.
- **Etiquetado de productos en el fraccionamiento:** se etiqueta cada producto generado (formato tipo ISBT 128), vinculado al número de donación. Opcional por entidad: etiqueta de **cuarentena** que diferencie el estado.
- **Modificaciones** (irradiación, leucorreducción/filtrado, lavado, alícuotas, *pool*, etc.): cada proceso **crea un producto nuevo**, con nuevo código y descripción que indican sus nuevas características o condiciones, **sin perder nunca la traza del producto de origen**. Toda modificación de información o del producto (p. ej. filtrar) obliga a **volver a etiquetar**.
- **Liberación automática:** al validarse la analítica (y sin incidencias ni discrepancias), la unidad pasa sola a Disponible.
- **Bloqueo, desbloqueo y descarte** con causa; registro de la destrucción física. Quién puede hacer cada acción se define con los permisos de cada usuario.
- **Ficha de trazabilidad**: línea de tiempo completa de la bolsa y sus productos, desde el donante hasta el paciente. **Toda acción queda trazada con fecha, hora y usuario.**
- Cuarentena y retiro de unidades (*lookback*).
- **Control de calidad de componentes** _(acción opcional, se habilita por entidad)_:
  - **Función:** verificar periódicamente que los productos elaborados cumplen sus especificaciones, como exige la normativa (en Chile, NGT N°155/2013; referencia internacional: Guía del Consejo de Europa).
  - **Qué hace:** selecciona muestras según una frecuencia configurable por producto (p. ej. 1% de la producción con un mínimo mensual); registra los parámetros de cada producto (p. ej. glóbulos rojos: volumen, hemoglobina, hematocrito, hemólisis, leucocitos residuales; plaquetas: volumen, recuento, pH; plasma: factor VIII; crioprecipitado: fibrinógeno y factor VIII; controles microbiológicos) contra rangos configurables; marca cada muestra como conforme o no conforme.
  - **Qué se espera:** un % de cumplimiento mensual por producto frente a la meta configurada (p. ej. ≥ 90%), alertas y **no conformidades** cuando no se cumple, y el historial disponible en Explotación de datos para auditorías.

### 5. Stock
- **Un solo stock por entidad**: tablero de inventario por grupo y producto (cantidad, días para vencer, estado).
- **Ubicación física** _(opcional, previa configuración)_: se registran los equipos (refrigerador, congelador, agitador) y se parametrizan sus posiciones posibles (estante, bandeja, etc.); luego cada unidad puede ubicarse en una posición.
- **Niveles de stock** por grupo y producto: valores **mínimo y máximo** configurables, con tres niveles de semáforo: **óptimo, bajo y crítico**. Al llegar a bajo o crítico se genera una alerta (y se puede sugerir una convocatoria en Contacto).
- **Alertas de vencimiento** configurables **por familia de producto** (glóbulos rojos, plasma, plaquetas, crioprecipitado…): cada familia define con cuánta anticipación se avisa, y los productos creados dentro de esa familia heredan la regla.
- **Temperaturas de equipos**, de dos maneras: **registro manual** (lecturas periódicas del operador) y **sensores automáticos** a través de la integración con sistemas de monitoreo del mercado (ver *Conexiones*). Alarmas por fuera de rango.
- **Inventario físico** _(opción habilitable)_: pantalla con dos elementos: (1) selector de **familia de producto** que se va a contar (glóbulos rojos, plaquetas, plasma, etc.) y (2) una **franja de lectura** donde se pega o lee el número de unidad; **al instante** se compara contra el almacén y muestra **OK** si la encuentra (en esa familia y en stock) o un **error/mensaje** si no la encuentra o no corresponde. Al cerrar muestra **coincidentes, faltantes** (en sistema pero no leídas) y **sobrantes** (leídas pero no en stock o en otro estado), para conciliar. Lectura con pistola USB/Bluetooth (actúa como teclado), terminal Android usando la aplicación web, o lector con memoria que sube un archivo.

### 6. Distribución
- **Todo movimiento tiene origen y destino**, que pueden ser entidades del sistema o **externas** (hospitales o centros no conectados, registrados como destino/origen).
- Pedidos (componente, grupo, cantidad, urgencia) y preparación del despacho con lectura de códigos de barras; el sistema verifica que cada unidad esté Disponible, vigente y corresponda a lo pedido.
- **Recepción confirmada** entre entidades del sistema: la entidad de destino lee las bolsas al recibirlas y recién entonces entran a su stock; mientras tanto la unidad queda **en tránsito**.
- **Transporte y cadena de frío**, con lo que exige la normativa como obligatorio (estándares MINSAL usados en Chile):
  - Temperatura de **salida, transporte y llegada**.
  - **Hora de salida** del centro y **hora de llegada** al destino (UMT).
  - **Responsable del envío**, **responsable del transporte** y **responsable de la recepción**.
  - Control de temperatura del transporte, con rangos configurables por familia de producto, y registro de **fallas de transporte** con su plan de acción.
- **Devoluciones entre centros:**
  - Se hacen **sobre la misma guía o reporte de despacho compartido** entre los centros, referenciándolo. Se contemplan los dos casos: el pedido vino de un centro **dentro del sistema**, o se creó un pedido para un hospital **fuera de la red** para trazar la salida y la entrada.
  - Siempre con **motivo**. Devolución **total o parcial**: opción "devolver todas" o marcar la(s) unidad(es) a devolver (p. ej. de un pedido de 4 se devuelve 1).
  - Mismos registros de transporte (temperaturas, horas, responsables).
  - **Al recibir**, el sistema revisa con reglas configurables (temperaturas, tiempo fuera de rango, vigencia, integridad) y permite **ingresar** al stock o **rechazar/devolver**. Si las reglas no se cumplen, no permite el ingreso.
  - **Confirmación al ingresar** _(opcional, habilitable)_: repetir grupo ABO y Rh, ampliable a anticuerpos.
  - La unidad conserva toda su traza.
- **Guías de despacho configurables por entidad** (hospital o centro que envía): datos, cabeceras, firmas y logos propios.
- Historial de despachos por origen y destino.

### 7. Pacientes
- Buscar o registrar paciente (documento único en todo el sistema, ficha clínica, hospital, servicio).
- **Paciente sin identificar (NN):** en urgencias se crea con un número provisorio y luego se **fusiona** con el paciente real, conservando toda la traza.
- Muestra pretransfusional: grupo y confirmación, Rh, anticuerpos irregulares, identificación de anticuerpos, prueba cruzada, Coombs directo, fenotipo.
- **Vigencia de la muestra configurable**, indicando **qué controla** (p. ej. solo el grupo, o solo los anticuerpos/prueba cruzada): al vencer, el sistema exige nueva muestra para lo que corresponda.
- Historial transfusional y anticuerpos conocidos.
- **Solicitud de componentes o productos** (diseño propio, campos según la referencia enviada por Felipe; **obligatorios en negrita**):
  - *Paciente:* **historia clínica**, **tipo y número de documento**, **apellidos**, **nombre**, **fecha de nacimiento** y **edad** (calculada), **sexo**, **nombre social**, foto (opcional).
  - *Solicitud:* **número de petición** (automático), **fecha** y **hora**, **episodio**, **previsión**, **origen** (entidad), **servicio**, **sala/cama**, **médico**, **diagnóstico** (catálogo), **motivo** (catálogo), tipo de cirugía, **prioridad**, **componente o producto**, **número de unidades**, previstas para (fecha y hora), transfusiones previas, embarazos, observaciones y muestra asociada.
  - *Acciones desde la solicitud:* grabar, registrar muestra, imprimir, documentos, resultados, reservar, enviar y condiciones especiales del producto (p. ej. irradiado, filtrado).
- **Brechas detectadas frente a normativa e integración con HIS** _(revisadas con Felipe: se adoptan los tipos de documento NIP, IPE y RUN materno y la integración habilitable; el resto **no se agrega como obligatorio** y queda como referencia. El **consentimiento informado se incluye**, por ser exigencia legal de la Ley chilena 20.584)_. Revisado contra el perfil de Paciente del Núcleo de Interoperabilidad de Datos del MINSAL (NID, HL7 FHIR), la guía HL7 Chile *CL Core*, los estándares de acreditación de bancos de sangre (Superintendencia de Salud) y la Ley 20.584:
  - *Identificación:* identificador con tipo, **dígito verificador** y **país emisor**; pasaporte con fecha de vencimiento; además **NIP** (Número de Identificación Provisorio de FONASA, para quien aún no tiene RUN), **IPE** (Identificador Provisorio del Extranjero) y **RUN materno** (recién nacidos sin RUN) _(aprobados)_.
    - **Identificador único en todo el sistema:** cada identificador (tipo + número [+ país emisor] [+ correlativo]) es **único en toda la base multi-entidad**, sin posibilidad de doble registro; todas las entidades comparten la misma ficha del paciente (y del donante). Antes de crear, el sistema busca coincidencias y bloquea el duplicado.
    - *RUN materno sin duplicar a la madre*: el recién nacido se identifica con tipo "RUN materno" + RUN de la madre + **correlativo de nacimiento** (RN1, RN2 en partos múltiples). La unicidad es tipo + número + correlativo, por lo que nunca choca con el registro de la madre, que queda vinculada como paciente. Cuando el recién nacido obtiene su RUN, se agrega como identificador principal y se conserva todo su historial.
  - *Datos del paciente:* **sexo registral** y **sexo biológico** por separado (el biológico importa para reglas transfusionales, p. ej. RhD y Kell en mujeres en edad fértil); identidad de género (opcional); **nacionalidad**; **teléfono móvil y correo**; **fallecido** (fecha); **peso** (dosis pediátricas); pueblo originario (opcional).
  - *Médico solicitante:* identificado con **RUT** y **registro en la Superintendencia de Salud**.
  - *Indicación clínica:* diagnóstico codificado con **CIE-10**; **valores de laboratorio que justifican la indicación** (hemoglobina, plaquetas, TP/INR, fibrinógeno) y su fecha.
  - *Antecedentes transfusionales:* reacciones previas, anticuerpos conocidos, trasplantes; **requerimientos especiales** del producto (irradiado, leucorreducido, CMV negativo, fenotipado).
  - ***Consentimiento informado*** (Ley 20.584 y estándar de acreditación DP-1.2): acepta/rechaza, fecha, médico, **representante legal** (menores o pacientes sin capacidad), autorización de emergencia sin consentimiento y revocación.
  - *Muestra:* quién la extrajo, fecha y hora, e identificación verificada.
  - *Integración con HIS* _(funcionalidad habilitable, ver Conexiones)_: recibir pacientes y episodios por **HL7 v2 (ADT)** o **FHIR (Patient, Encounter, Coverage)**; recibir solicitudes (**HL7 v2 OML/ORM** o **FHIR ServiceRequest**) y devolver resultados y estado (**ORU** / **FHIR Observation**). Los campos se mapean a los perfiles CL Core / NID (episodio → Encounter, previsión → Coverage, médico → Practitioner).
- **Consentimiento informado** _(obligatorio, Ley 20.584 sobre derechos y deberes de los pacientes)_: registrado en la solicitud de componentes o en la ficha del paciente: acepta / rechaza, fecha, médico que informa, **representante legal** (menores o pacientes sin capacidad de decidir), **autorización de emergencia** sin consentimiento (médico tratante) y **revocación** con fecha. Documento firmado adjuntable.
- **Solicitud de laboratorio / analítica del paciente** (p. ej. grupo y Rh, anticuerpos irregulares, Coombs): mismos campos que la solicitud de componentes, **sin prioridad, componente ni número de unidades**; se indican las pruebas solicitadas y la muestra.
- Sugerencia de unidades compatibles según reglas (ABO, Rh, fenotipo, anticuerpos) y prueba cruzada.
- **Emergencia vital:** entrega sin pruebas completas, **configurable** (p. ej. O negativo, ampliable a otras combinaciones como O positivo). Siempre requiere la **confirmación de un usuario**, que queda en auditoría como quien acepta flexibilizar la regla; las pruebas se completan después.
- Reserva de unidades con **duración configurable**. Al vencer, opciones: **volver al almacén**, **volver a reservar** al mismo paciente o **reservar a otro paciente**.
- Registro de la transfusión (inicio, término, volumen). La verificación con **pulsera no es obligatoria** (no todos los centros la usan); el detalle de la administración y verificación se define en **Seguridad transfusional** (punto aparte).
- Reacciones transfusionales, investigación y notificación (hemovigilancia), en conjunto con Seguridad transfusional.

### T. Administración
- **Entidades autónomas:** cada entidad administra sus propios usuarios, perfiles, reglas, rangos y configuraciones.
- **Estandarización común:** catálogos que deben ser homogéneos entre entidades (p. ej. **códigos y descripciones de productos**) se administran a nivel central. Se debe contemplar si la instalación es de **una sola entidad** o **en red con más hospitales** (en una sola entidad, esa entidad administra también lo común).
- Alta dinámica de entidades (bancos de sangre, UMT, hospitales).
- **Perfiles asociados a la función** (p. ej. administrativo, técnico, profesional, administrador) con **nombres configurables** y **permisos configurables** por acción.
- Reglas de aptitud del donante, de validación y de compatibilidad; umbrales de stock; vencimientos por familia; listas configurables (causas de diferimiento y descarte, tipos de bolsa, etc.).

### 8. Explotación de datos
- **Forma de construir listados** _(por decidir con [maqueta](https://claude.ai/artifact/QPM6oJhvGNNLNiyEkaFPkG))_: (A) constructor libre de listados (eliges datos, columnas, filtros combinables, agrupación y gráfico) y/o (B) catálogo de reportes predefinidos con filtros. Recomendación: ambos; un listado útil armado en A se puede "promover" a reporte de B.
- **Informes oficiales REM** (MINSAL: A11, A17, A19a y A25) como reportes predefinidos, con **mapeo REM configurable** de cada catálogo a sus líneas. Detalle y datos que exigen: [REM.md](REM.md).
- **Envíos programados:** cualquier listado o reporte se puede programar para envío periódico (p. ej. listado de validaciones diario o semanal).
- **Exportación flexible** en distintas extensiones (Excel, CSV, PDF, etc.) **sin perder el formato**.
- **Visibilidad:** cada entidad ve solo sus datos.
- Indicadores habituales: donaciones por período, sede y campaña; diferimientos; descartes y causas; stock diario; transfusiones por servicio; reacciones; tiempos de respuesta.
- Bitácora inmutable de todas las acciones (auditoría), consultable aquí.

## 6. Diseño de menús y pantallas

### Estructura general

> **Decisión (09-12-2026): Estilo B.** Barra superior con los módulos y, dentro de cada módulo, una **barra de submenús horizontal** (pestañas) bajo la barra principal, para no tapar la pantalla de trabajo. Maqueta: [menús y pantallas](https://claude.ai/artifact/2W7P8fiHSoPvdpfJU4QUrP#play-B-Inicio). El esquema de menú lateral de abajo queda como referencia descartada.

Barra lateral con los módulos, buscador global arriba y área de trabajo al centro. El buscador acepta RUT, código de bolsa, código de componente o nombre, y lleva directo a la ficha que corresponda.

```
┌──────────────────────────────────────────────────────────────────┐
│ 🩸 Banco de Sangre   [ Buscar RUT, bolsa, componente, paciente ] │  Usuario ▾
├───────────────────┬──────────────────────────────────────────────┤
│ Inicio            │                                              │
│ Contacto        ▸ │                                              │
│ Donantes        ▸ │               Área de trabajo                │
│ Analítica       ▸ │                                              │
│ Gestión unidades▸ │                                              │
│ Stock           ▸ │                                              │
│ Distribución    ▸ │                                              │
│ Pacientes       ▸ │                                              │
│ ───────────────── │                                              │
│ Explotación datos▸│                                              │
│ Administración  ▸ │                                              │
└───────────────────┴──────────────────────────────────────────────┘
```

Cada usuario ve solo los módulos y acciones de su rol.

### Menú por módulo

| Módulo | Opciones del menú |
|--------|-------------------|
| **Inicio** | Tablero: stock por grupo, unidades por vencer, solicitudes pendientes, donaciones del día, alertas |
| **Contacto** | Campañas · Agenda de citas · Listas de llamado · Mensajes enviados · Avisos de resultados |
| **Donantes** | Buscar donante · Nuevo donante · Atención del día · Extracción · Diferimientos · Reacciones adversas |
| **Analítica** | Recepción de muestras · Listas de trabajo · Ingreso de resultados · Repeticiones · Validación · Reactivos y confirmatorias |
| **Gestión de unidades** | Fraccionamiento · Liberación · Etiquetas · Modificaciones · Descartes · Ficha de trazabilidad · Retiros |
| **Stock** | Tablero de inventario · Ubicaciones · Movimientos · Alertas · Temperaturas · Inventario físico |
| **Distribución** | Pedidos · Preparar despacho · Guías de despacho · Recepciones · Devoluciones |
| **Pacientes** | Buscar paciente · Solicitudes · Pruebas pretransfusionales · Compatibilidad y reserva · Transfusión · Reacciones |
| **Explotación de datos** | Constructor de listados · Estadísticas · Donación · Analítica · Unidades y descartes · Stock · Distribución · Transfusión · Auditoría |
| **Administración** | Usuarios y roles · Sedes y hospitales · Reglas · Umbrales · Listas · Configuración |

### Pantallas clave

**Inicio (tablero)**
```
┌ Stock disponible por grupo ───────────────────────────────┐
│  O-  12  │  O+  85  │  A-   6  │  A+  60  │  B- 3 ⚠ │ ... │
├ Por vencer (72 h) ─────────┬ Solicitudes pendientes ──────┤
│ 8 plaquetas · 4 GR         │ 3 urgentes · 5 rutina        │
├ Donaciones hoy ────────────┼ Alertas ─────────────────────┤
│ 24 atendidos · 19 extraídas│ 2 resultados reactivos       │
└────────────────────────────┴──────────────────────────────┘
```

**Ficha del donante**: encabezado con nombre, RUT, edad, grupo ABO/Rh y estado (apto / diferido hasta tal fecha). Pestañas: *Datos · Donaciones · Resultados · Diferimientos · Contactos*. Botón principal "Nueva atención".

**Atención del día (asistente paso a paso)**: 1 Identificación → 2 Encuesta → 3 Examen médico → 4 Decisión → 5 Extracción. Si la decisión es "diferido", el asistente termina y registra la causa.

**Ingreso y validación de resultados (Analítica)**: tabla por lista de trabajo con una fila por donación y una columna por prueba; reactivos en rojo; casillas para validar en bloque. Solo se pueden validar las filas completas.

**Ficha de trazabilidad de la unidad (pantalla central del sistema)**
```
Bolsa 2026-000123  ·  Donante: J. Pérez (O+)  ·  Estado: TRANSFUNDIDA
──────────────────────────────────────────────────────────────────────
08/12 09:10  Atención y examen médico      Apto          T. Rojas
08/12 09:25  Extracción 450 ml             Bolsa triple  T. Rojas
08/12 13:40  Fraccionamiento y etiquetas   GR + PFC + PQ M. Soto
09/12 11:05  Analítica validada            Negativa      Dra. Lagos
09/12 11:30  Liberación GR                 Disponible    M. Soto
10/12 16:00  Despacho a Hospital Regional  Guía 5521     C. Díaz
10/12 18:20  Reserva para paciente P-778   Cruzada OK    C. Díaz
10/12 19:05  Transfusión                   Sin reacción  Enf. Vera
──────────────────────────────────────────────────────────────────────
Componentes: GR (transfundido) · PFC (en stock, cong. B2) · PQ (vencido, descartado)
```

**Tablero de stock**: matriz grupo × componente con cantidad y semáforo según mínimos; al hacer clic se ve la lista de unidades ordenadas por vencimiento.

**Preparar despacho**: se elige el pedido, se leen las bolsas con el lector de códigos y el sistema marca en verde las válidas y en rojo las que no corresponden (grupo, vencida, no liberada). Al confirmar se imprime la guía.

**Ficha del paciente**: grupo, anticuerpos conocidos, solicitudes activas, unidades reservadas e historial transfusional, cada una con enlace a la ficha de trazabilidad de la bolsa.

## 7. Stack (confirmado 09-12-2026)

- **Django** (Python) con su panel de administración: usuarios, permisos y auditoría.
- **PostgreSQL** como base de datos.
- **HTML + HTMX** para la interfaz (Estilo B con submenús), sin aplicación JavaScript aparte.
- **Docker**: el mismo paquete se instala en la nube o en un servidor local. Primera instalación en el PC de Felipe.
- **Servicios aparte** para conexiones (analizadores, sensores, HIS, mensajería), para aislar fallas.
- **Pruebas automáticas** (pytest) de cada regla crítica, en cada cambio (GitHub Actions).

## 8. Plan por etapas (acordado 09-12-2026)

Escenario de validación: 2 centros (centro de sangre y UMT) y 2 usuarios, instalado en el PC Windows de Felipe (Docker Desktop + WSL2). Desde el día 1 existe un solo modelo de datos y la ficha de trazabilidad. Cada etapa termina con un escenario de prueba.

0. **Base:** entidades, usuarios y perfiles, catálogos, auditoría, numeración y etiquetas, ficha de trazabilidad. _Prueba: crear centros y usuarios, ver auditoría._
1. **Donantes:** registro, cuestionario dinámico, examen, extracción, reacciones. _Prueba: donante apto y rechazado._
2. **Analítica:** resultados manuales, validación, grupo confirmatorio, algoritmo de reactivos. _Prueba: donación normal y reactiva._
3. **Gestión de unidades:** fraccionamiento, liberación automática, modificaciones, etiquetas. _Prueba: bolsa → GR, plasma, plaquetas._
4. **Stock y Distribución:** stock, alertas, despacho a la UMT, recepción, devoluciones. _Prueba: envío entre centros._
5. **Pacientes (UMT) y Seguridad transfusional:** petición, muestra, compatibilidad, reserva, control junto a la cama, transfusión, reacciones. _Prueba: recorrido completo bolsa → paciente._
6. **Explotación de datos y Contacto:** listados, REM, foto diaria de stock, citaciones, correo. _Prueba: REM del mes de prueba._
7. **Conexiones:** analizadores, sensores, HIS, mensajería, ISBT 128, según disponibilidad para probar.
8. **Lookback, trazabilidad inversa y portal del donante.**

## 9. Consideraciones

- **Principio de diseño: las reglas deciden, no los permisos.** Evitar delegar decisiones críticas en usuarios con "permisos especiales": el sistema evalúa reglas configurables y solo permite las acciones que las cumplen; el usuario ejecuta y queda registrado. Los permisos definen quién puede ejecutar cada acción, no quién puede saltarse una regla.
- **Conservación de registros:** al menos 10 años (Dto. 161/82).
- Datos de salud sensibles: acceso por roles, cifrado, respaldos y auditoría desde el primer día (Ley 19.628, Ley 21.719 de protección de datos personales y Ley 20.584 en Chile).
- Si se usa en un banco de sangre real, el equipo clínico responsable debe validar reglas y procesos.

## 10. Preguntas abiertas (respondidas 09-12-2026)

1. **¿Para quién es?** Por ahora, un proyecto propio de Felipe, basado en su conocimiento y su experiencia como usuario.
2. **¿Quiénes lo usarán?** Los tres grupos: personal del banco y la UMT; personal clínico de los servicios (toma de muestra, transfusión); donantes (portal). Qué hace cada uno y cómo se detalla más adelante.
3. **¿Dónde se instala?** Debe soportar ambas: nube central e instalación en servidores de cada hospital.
4. **Tamaño inicial:** 2 centros (uno como centro de sangre y gestión, otro como UMT) y 2 usuarios (uno por centro), para validar flujos y construir ejemplos de cada escenario.

## 10b. Temas pendientes para puntos aparte

- **Seguridad transfusional** _(se desarrolla en paralelo)_: verificación paciente ↔ unidad al administrar (con o sin pulsera: lectura de códigos, doble chequeo de identidad), signos vitales antes, durante y después, registro del acto transfusional, detección y notificación de reacciones (hemovigilancia) y eventos centinela.
- **Conexiones:** integración con analizadores y otros sistemas: ficheros, ASTM, HL7 y socket (TCP/IP).
  - **Integración con HIS** _(habilitable por entidad)_: HL7 v2 (ADT, OML/ORM, ORU) y HL7 FHIR (perfiles CL Core / NID MINSAL) para pacientes, episodios, solicitudes y resultados.
  - **Sensores de temperatura:** los sistemas de monitoreo del mercado (p. ej. ELPRO, Testo Saveris, Dickson, SensoScientific, Kelsius) usan sensores inalámbricos (radio, LoRaWAN o celular) que envían a un *gateway* y a una plataforma propia (local o en la nube). Para recibir sus datos se necesita que la plataforma ofrezca **API (REST/webhooks)**, **MQTT** o exportación de archivos; el sistema guarda las lecturas por equipo y genera alarmas y bloqueos. Al elegir proveedor hay que exigir API abierta y cumplimiento GxP / 21 CFR Part 11.

## 11. Decisiones acordadas

Registro de lo que se va acordando en la revisión, módulo por módulo.

| Fecha | Tema | Decisión |
|-------|------|----------|
| 08-12-2026 | Alcance | Un solo sistema y una sola base de datos, desde la donación hasta la transfusión; la bolsa es el eje de la trazabilidad. |
| 08-12-2026 | Módulos | Contacto, Donantes, Analítica, Gestión de unidades, Stock, Distribución y Pacientes, más Explotación de datos y Administración. |
| 08-12-2026 | Definiciones | Analítica = laboratorio; Contacto = captación y comunicación con donantes. |
| 08-12-2026 | Proceso | Se revisa la propuesta punto por punto (desde el 4) antes de programar. |
| 08-12-2026 | Donantes | La atención (examen médico con la encuesta incluida) y la extracción quedan dentro de Donantes. |
| 08-12-2026 | Gestión de unidades | Fraccionamiento y etiquetado quedan en Gestión de unidades. |
| 08-12-2026 | Pacientes | La reserva y el estudio de compatibilidad se hacen en la UMT (módulo Pacientes); Stock solo muestra el estado. |
| 08-12-2026 | Multi-entidad | Una única base para muchas entidades, que se agregan de forma dinámica (mínimo 1, máximo según recursos). |
| 08-12-2026 | Estados de la unidad | Aprobados: Extraída, En cuarentena, Pendiente de validar, Pendiente de etiqueta, Entregada para transfundir y Vencida (agregados 09-12-2026), Disponible, Bloqueada, Reservada, Despachada, Devuelta, Transfundida y Descartada. **Punto 4 cerrado.** |
| 08-12-2026 | Contacto | Convocatorias con filtros por motivo (p. ej. bajo stock) y grupo; citas por todos los medios; canales correo, SMS, WhatsApp y llamada. |
| 08-12-2026 | Contacto | No se convoca a rechazados, salvo rechazo temporal ya cumplido a la fecha de la invitación. |
| 08-12-2026 | Contacto | Se hacen colectas extramuros: se gestionan como campañas. Cada canal tiene requisitos de activación documentados. |
| 08-12-2026 | Contacto / Donantes | Aviso de resultados reactivos y consejería se gestionan en el universo del donante. **Contacto cerrado.** |
| 08-12-2026 | Donantes | Identificación por RUT, permitiendo también pasaporte u otros tipos de documento. |
| 08-12-2026 | Donantes | Cuestionario dinámico: crear preguntas, asociar respuestas a rechazos y abrir preguntas nuevas según la respuesta. |
| 08-12-2026 | Donantes | Examen médico con todo lo que exija la normativa y la seguridad (incl. presión sistólica y diastólica); parámetros y rangos de aceptación/rechazo configurables. |
| 08-12-2026 | Donantes | Clase: sangre total o aféresis (catálogo configurable de tipos y productos). Tipo: altruista (al almacén de la entidad), reposición (reservada al paciente registrado), autóloga (reservada al mismo donante). |
| 08-12-2026 | Donantes / Stock | Reserva de reposición liberable desde la solicitud de componentes o desde Stock, conservando trazabilidad y origen de reposición. |
| 08-12-2026 | Donantes | Intervalos entre donaciones por sexo y tipo de donación, precargados según la normativa vigente del país y editables. |
| 08-12-2026 | Donantes | El número de donación se asigna solo al quedar apto en el examen médico, nunca antes. |
| 08-12-2026 | Donantes | En la extracción se registra lote de bolsa y kit (y lo que exige NGT 212 / Guía de Colecta 2024). No se imprimen etiquetas de producto; solo el identificador de donación que exige la norma, y opcionalmente una etiqueta de cuarentena. |
| 08-12-2026 | Gestión de unidades | Las etiquetas de producto se imprimen al fraccionar (cada producto generado), no en la extracción ni en la validación. La extracción hereda el número de donación. **Donantes cerrado.** |
| 08-12-2026 | Analítica | Tres pilares: inmunohematología, serologías y NAT (opcional). Resultados manuales o por analizador (detalle en *Conexiones*). |
| 08-12-2026 | Analítica | Algoritmos de repetición configurables: inicial → duplicado → confirmatoria, generando pruebas según resultados. |
| 08-12-2026 | Analítica | Validación de un nivel, con opción de doble validación. Grupo + grupo confirmatorio; toda discrepancia detiene el proceso. |
| 08-12-2026 | Analítica / Pacientes | Las pruebas pretransfusionales de pacientes se registran en Pacientes (UMT). |
| 08-12-2026 | Analítica | Algoritmo base de reactivos aprobado (inicial → duplicado → repetidamente reactiva → confirmatoria → lookback), configurable. **Analítica cerrada.** |
| 08-12-2026 | Gestión de unidades | Fraccionamiento registra equipo, programa y tiempos, y valida que el producto se pueda obtener de la bolsa registrada. |
| 08-12-2026 | Gestión de unidades | Catálogo de productos configurable (código, descripción, características y procesos de modificación permitidos). |
| 08-12-2026 | Gestión de unidades | Cada modificación crea un producto nuevo con nuevo código, conservando la traza del origen; toda modificación obliga a reetiquetar. |
| 08-12-2026 | Gestión de unidades | Liberación automática al validar. Permisos por usuario; toda acción trazada con fecha, hora y usuario. |
| 08-12-2026 | Gestión de unidades | Control de calidad de componentes como acción opcional habilitable, con función y resultados esperados documentados. **Gestión de unidades cerrada.** |
| 08-12-2026 | Stock | Un solo stock por entidad. Ubicación física opcional, previa configuración de equipos y posiciones. |
| 08-12-2026 | Stock | Mínimos y máximos con niveles óptimo, bajo y crítico, con alertas. Aviso de vencimiento configurable por familia de producto (heredado por sus productos). |
| 08-12-2026 | Stock | Temperaturas por registro manual y por sensores (integración en *Conexiones*). |
| 08-12-2026 | Stock | Inventario físico como opción: pantalla que toma cada número leído y lo compara con el stock. **Stock cerrado.** |
| 08-12-2026 | Distribución | Todo movimiento con origen y destino (del sistema o externos). Recepción confirmada por el destino; unidad en tránsito mientras tanto. |
| 08-12-2026 | Distribución | Transporte con los registros obligatorios de la normativa (temperaturas y horas de salida y llegada, responsables). Guías de despacho configurables por entidad. |
| 08-12-2026 | Distribución | Devoluciones sobre la misma guía compartida, para centros dentro o fuera de la red; con motivo; totales o parciales (marcar unidades). |
| 08-12-2026 | Distribución | Al recibir, ingresar o rechazar según reglas; confirmación opcional de grupo y Rh (ampliable a anticuerpos). **Distribución cerrada.** |
| 08-12-2026 | General | Principio: las reglas del sistema deciden; evitar delegar decisiones en usuarios con permisos. |
| 08-12-2026 | Pacientes | Dos tipos de solicitud: de componentes/productos (campos obligatorios según referencia de Felipe) y de laboratorio/analítica (mismos campos sin prioridad, componente ni número de unidades). |
| 08-12-2026 | Pacientes / Conexiones | Integración con HIS como funcionalidad habilitable (HL7 v2 y FHIR). |
| 08-12-2026 | Pacientes | Tipos de documento NIP, IPE y RUN materno. Identificadores únicos en todo el sistema (multi-entidad), sin doble registro; recién nacido = RUN materno + RUN de la madre + correlativo. |
| 08-12-2026 | Pacientes | Los demás campos detectados en la revisión normativa (CIE-10, valores de laboratorio, etc.) no se agregan como obligatorios. Consentimiento informado se incluye (Ley 20.584). |
| 08-12-2026 | Pacientes | Paciente NN con número provisorio y fusión posterior. Vigencia de muestra configurable indicando qué controla (grupo o anticuerpos). |
| 08-12-2026 | Pacientes | Emergencia vital configurable (O-, ampliable a O+ u otras), siempre con confirmación de usuario auditada. |
| 08-12-2026 | Pacientes | Reserva con duración configurable; al vencer: volver al almacén, re-reservar o reservar a otro paciente. Pulsera no obligatoria. **Pacientes cerrado.** |
| 08-12-2026 | Seguridad transfusional | Nuevo punto a desarrollar en paralelo. |
| 08-12-2026 | Explotación de datos | Envíos programados; exportación flexible sin perder formato; cada entidad ve sus datos; REM como reportes predefinidos (Felipe enviará formatos). Constructor libre vs. predefinidos: se decide con maqueta. |
| 08-12-2026 | Administración | Entidades autónomas, salvo estandarizaciones comunes (códigos y descripciones de productos); considerar instalación de una entidad o en red. Perfiles por función con nombres y permisos configurables. |
| 09-12-2026 | Pantallas | Se elige el Estilo B (barra superior + tarjetas) con submenús horizontales por módulo que no tapan la pantalla. |
| 09-12-2026 | Pantallas | Maquetas Estilo B aprobadas como base. Pendiente para el diseño detallado: reubicar elementos, sumar datos en pantalla y agruparlos (pestañas/secciones plegables) para no saturar. |
| 09-12-2026 | Explotación de datos | Se usan ambos enfoques. A) Listados: constructor libre pero controlado (campos/filtros de un catálogo definido por el administrador, sin consultas libres; campos visibles según perfil y entidad; cada ejecución y exportación auditada con usuario, fecha, filtros y filas; listados personales que el administrador publica para compartir o programar envíos; límite de filas configurable; marca en exportaciones). B) Reportes: predefinidos y orientados a estadística (REM, indicadores, gráficos), formato fijo y validado, el usuario solo filtra, fórmulas versionadas para reproducibilidad. |
| 09-12-2026 | Donantes (REM 1) | La ficha de registro del donante incluye: identidad de género (Hombre, Mujer, Hombre trans, Mujer trans, No binario, No informa; Ley 21.120) más un "sexo de referencia clínica" que usan las reglas de hemoglobina, intervalos y volemia, y una pregunta de terapia hormonal en el cuestionario con regla configurable (por defecto, referencia Irlanda/Reino Unido: dosis estable ≥12 meses para usar el sexo de identidad, sin aféresis si la volemia no es estimable). No se encontró norma chilena específica: validar con MINSAL, pueblo originario (desplegable con los pueblos reconocidos por ley: Ley 19.253 y sus modificaciones, Ley 21.273 Chango y Ley 21.606 Selk'nam, más "Ninguno" y "No informa", catálogo editable) y país de nacimiento. |
| 09-12-2026 | Donantes (REM 2) | Consejería VIH: la pre se marca en la atención del donante y la post se registra en el universo donante al entregar un resultado reactivo, ambas con fecha, hora y usuario. Alimentan el REM A19a automáticamente. |
| 09-12-2026 | Donantes (REM 3) | Reacciones adversas del donante: se registran siempre en la extracción y se pueden editar o agregar después (reacciones post donación), con fecha, hora y usuario en cada cambio. Catálogo editable basado en la clasificación ISBT (locales, generales/vasovagales, de aféresis, otras), con gravedad, si requirió atención y mapeo a líneas del REM A25. |
| 09-12-2026 | Stock (REM 4) | Foto diaria automática del stock a una hora configurable por centro, de todos los productos y grupos. El REM A25 C.5/C.6 usa solo GR (O+, A+, B+, O−, A−) para contar días bajo óptimo (centro, 7 días) y bajo mínimo (UMT, 3 días); el resto alimenta gráficos de tendencia. |
| 09-12-2026 | Distribución (REM 5) | Al crear un destino (de la red o externo) se registra obligatoriamente su sector: público, privado o FF.AA. Cada despacho lo hereda y el REM A25 D lo toma automáticamente. |
| 09-12-2026 | Pacientes (REM 6) | Previsión en la ficha del paciente (FONASA A-D, ISAPRE, FF.AA. Capredena/Dipreca, particular, otra) y de ella se deduce beneficiario para el A17. Tipo de atención en cada solicitud (cerrada, abierta, urgencia), desde el HIS si está integrado. Embarazada: al grabar la petición, la opción aparece solo si el sexo del paciente lo permite (mujer u hombre trans) y la edad calculada desde la fecha de nacimiento está en el rango fértil configurable (por defecto 10 a 55 años); si es sí, se exigen las semanas de gestación. |
| 09-12-2026 | Pacientes (REM 7) | Aféresis terapéutica y sangría se registran como paciente (no donante), con un tipo de petición "procedimiento terapéutico" (orden médica, indicación, catálogo editable de procedimientos). Cada procedimiento tiene su propio formulario configurable (como el cuestionario dinámico) con plantillas por defecto según ASFA/AABB: p. ej. recambio plasmático (volemia y volumen plasmático estimados, volúmenes recambiados, fluido de reposición, anticoagulante, acceso vascular, signos vitales y laboratorio pre/post); sangría (Hb/Hto pre, ferritina si aplica, volumen extraído, signos vitales). Ejecución trazada con fecha, equipo, volumen, reacciones y usuario. La bolsa de sangría se descarta con causa terapéutica y nunca entra a stock. Opción habilitable (deshabilitada por defecto) para que un paciente de hemocromatosis que cumpla criterios done por Donantes. Alimenta REM A25 H.2. |
| 09-12-2026 | Donantes (REM 8) | Plasma convaleciente: tipo de donación por aféresis habilitable en Donantes, con formulario propio (enfermedad de origen, fecha de recuperación, título de anticuerpos). CPH: solo se registra la recolección como procedimiento habilitable (donante o paciente, autóloga/alogénica, origen periférico/médula, fecha, equipo, volumen, usuario) para REM A25 H.1 y trazabilidad. Procesamiento, criopreservación, inventario e infusión de CPH son terapia celular (FACT-JACIE) y quedan fuera del alcance actual, como posible módulo futuro habilitable. |
| 09-12-2026 | Seguridad transfusional (1) | Toma de muestra en el servicio clínico: el usuario se identifica (usuario y contraseña), identifica al paciente por historia clínica o documento de registro y asocia la muestra a esa persona; los tubos llevan el número de la pulsera de seguridad (si la pulsera está habilitada). Se registra quién tomó la muestra, fecha y hora. Al recibir la muestra, la UMT verifica si existe una petición de componentes para ese paciente y le añade la muestra; si no coincide, se rechaza con causa. Si no hay grupo histórico, el sistema exige grupo confirmatorio con segunda muestra antes de liberar GR (emergencia: O con confirmación de usuario). Rechazos registrados con causa para indicadores. Muestra sin petición activa: queda como "muestra en espera" durante su validez (configurable, p. ej. 72 h) y se asocia automáticamente cuando llega la petición; vencida, se descarta con causa. |
| 09-12-2026 | Seguridad transfusional (2) | Control junto a la cama: quien transfunde se identifica con usuario y contraseña; triple lectura pulsera ↔ unidad ↔ petición/etiqueta de compatibilidad; el sistema verifica asignación, vencimiento, vigencia de compatibilidad y grupo. Resultado "OK, puede transfundir" o "NO transfundir" con motivo, bloqueo y registro como casi error. Sin pulsera o lector: digitación con doble chequeo opcional de un segundo usuario. Configurable por centro (exigir lector, permitir digitar, exigir doble chequeo). |
| 09-12-2026 | Seguridad transfusional (3) | Registro de la transfusión: inicio (hora, usuario, signos vitales basales), control a los 15 min con aviso si falta, término (hora, volumen total/parcial, signos vitales, usuario), interrupción con motivo (si es sospecha de reacción abre la notificación). Al terminar, la unidad pasa a Transfundida. Signos vitales obligatorios y momentos de control configurables por centro. Unidad no transfundida devuelta a la UMT: hora de salida y regreso, y regla configurable de tiempo/temperatura decide si vuelve a stock o se descarta. |
| 09-12-2026 | Seguridad transfusional (4) | Reacciones transfusionales y hemovigilancia (definiciones ISBT, REM A25 F): notificación desde la cama o la interrupción (síntomas de lista, signos vitales, usuario, hora). Acciones automáticas: unidad bloqueada y devuelta para estudio; ante sospecha de contaminación bacteriana o TRALI se bloquean los co-componentes de la misma donación en toda la red; estudio de laboratorio sugerido (grupo, Coombs directo, compatibilidad, cultivos). Clasificación por médico de la UMT con catálogos editables (tipo, gravedad, imputabilidad, aguda/tardía, inmunológica/no). TRALI o sepsis confirmada abre estudio del donante en el universo donante (posible exclusión). Alerta en ficha del paciente aplicada a futuras peticiones. Informe exportable para hemovigilancia MINSAL. |
| 09-12-2026 | Seguridad transfusional (5) | Lookback: ante seroconversión confirmada (ISP) de un donante habitual, el sistema busca sus donaciones previas en un período configurable por marcador y lista el destino de cada componente (en stock: bloqueo y descarte; despachado: aviso al destino; transfundido: aviso a la UMT para citar y estudiar al paciente; fraccionamiento: notificación). Trazabilidad inversa: ante infección posiblemente transmitida en un paciente, lista todas sus unidades y donantes y abre su estudio. Ambos como expediente con estados (abierto, notificado, estudiado, cerrado), fechas y usuarios. Pantalla de trazabilidad completa desde unidad, paciente o donante. Bloque Seguridad transfusional cerrado. |
| 09-12-2026 | Conexiones (1) Analizadores | Conector configurable por equipo o por gestor (middleware): protocolo (ASTM E1394, HL7 v2, archivo, socket TCP/serial), dirección/carpeta, modo unidireccional o bidireccional (el bidireccional siempre disponible como opción). Prioridad: conectarse a los gestores de cada marca (Grifols Blood Typing Manager/Diana, Bio-Rad IH-Com, QuidelOrtho ORTHO Connect, Roche cobas infinity/navify, Immucor ImmuLINK) y en forma directa a equipos sin gestor; las tarjetas leídas manual o semiautomáticamente (DG Reader, IH-Reader, etc.) llegan por el gestor. Tabla de mapeo por conector (código de prueba ↔ prueba del sistema, interpretación de reacciones y puntos de corte). Resultados siempre "pendientes de validación" (validación simple, doble opcional, discrepancia detiene); alertas del equipo bloquean el resultado; bandeja de no asociados; mensaje original guardado para auditoría. Control de calidad registrado aparte, con bloqueo de validación por QC no aprobado como opción habilitable. Serología y NAT: Abbott ARCHITECT (distribuye Tecnigen; interfaz ASTM directa o vía middleware AlinIQ) y Procleix Panther con Procleix Xpress para pools (distribuye Grupo Bios; middleware Grifols Bloodstream, bidireccional). En NAT con pools, el sistema debe manejar la resolución de pools reactivos hasta la muestra individual. |
| 09-12-2026 | Conexiones (2) Temperatura | Conector de temperatura genérico con dos modos. Recibir: API REST/webhook, MQTT, archivo CSV/XML en carpeta o FTP. Ir a buscar (cada X minutos): API del fabricante, Modbus TCP o SNMP directo al equipo, base de datos o carpeta del software de monitoreo en solo lectura. Tabla de asignación sensor → equipo (Stock) o caja de transporte (Distribución); cada lectura alimenta alarmas, bloqueos e historial. Alarma "sin señal" por tiempo configurable. Equipos con rango por producto (por defecto según norma, editable); registro manual donde no hay sensor; alarma fuera de rango en pantalla y opcional por correo/SMS; fuera de rango más de un tiempo configurable bloquea las unidades del equipo hasta su evaluación; cierre de alarma con causa y acción; cajas de transporte con temperatura de salida/llegada y registrador opcional. |
| 09-12-2026 | Conexiones (3) HIS | Integración habilitable. Entrada: pacientes y movimientos (HL7 ADT / FHIR Patient, Encounter) incluidas fusiones de fichas; peticiones de componentes, laboratorio y procedimientos terapéuticos (HL7 OML/ORM / FHIR ServiceRequest). Salida: resultados y estado de petición (HL7 ORU / FHIR Observation); transfusiones realizadas y reacciones; prestaciones para cobro (HL7 DFT, opcional). Transporte HL7 MLLP sobre TCP, FHIR REST o archivos; colas de entrada/salida con reintentos y bandeja de errores; tablas de equivalencia de códigos (servicios, prestaciones, médicos, tipos de documento); cada mensaje original guardado; operación continua si el HIS cae, con envío diferido. |
| 09-12-2026 | Conexiones (4) Mensajería | SMS por API de proveedor (remitente registrado); WhatsApp solo por la API oficial de WhatsApp Business (empresa verificada en Meta, plantillas aprobadas, opt-in del donante); correo. Cada entidad configura en Administración una o más cuentas de correo propias (SMTP o OAuth Gmail/Microsoft 365) desde donde salen todas las notificaciones (citaciones, recordatorios, alarmas, listados programados), con botón de correo de prueba; opción de proveedor de envío masivo para volúmenes grandes. Plantillas por canal con variables, editables por entidad; consentimiento por canal con fecha y baja en cada mensaje (Ley 19.628 / Ley 21.719); estado de cada mensaje en el historial del donante; respuestas confirman o cancelan citas; nunca se envían resultados ni motivos de rechazo; envíos masivos trazados (usuario, destinatarios, filtro). |
| 09-12-2026 | Conexiones (5) Etiquetas | Soporte nativo de ISBT 128 (ICCBBA): DIN, códigos de producto, grupo, vencimiento, pruebas especiales y etiqueta estándar 100×100 mm (Code 128 y DataMatrix opcional). Es habilitable por entidad y no restringe: el sistema funciona igual de completo con numeración local configurable, sin ISBT 128. El número nace al aprobar el examen médico. Diseñador de etiquetas por entidad (bolsa, tubo, compatibilidad, pulsera, caja de transporte), impresión térmica (Zebra ZPL u otras). Lectores 1D/2D como teclado, con reconocimiento automático del tipo de código. |
| 09-12-2026 | Conexiones (6) ISP | No se encontró una integración pública del ISP: desde 2025 usa un sistema de formularios electrónicos web (virología: VIH, hepatitis B y C). Hay que consultar al ISP si ofrece integración y qué datos exige. Mientras tanto: el sistema prepara los datos para su formulario y traza cada envío (muestras, fecha, hora, usuario, número de envío) y su vuelta (fecha, hora, usuario, número de registro ISP, resultado, PDF adjunto); alerta por resultados pendientes más allá de un plazo configurable; el resultado alimenta el algoritmo de reactivos y el lookback. Conector de integración habilitable si el ISP lo ofrece. |
| 09-12-2026 | Conexiones (6) MINSAL y centros externos | REM exportado en el formato exigido, listo para subir; informe de hemovigilancia exportable. Centros fuera del sistema: archivo electrónico de despacho además de la guía impresa. Gestor de importación de unidades recibidas desde afuera, en lugar de digitar: archivo plano (CSV/XLSX/XML), lectura de las etiquetas (ISBT 128 o local), foto o PDF de la guía o de la etiqueta del producto con extracción automática de datos (OCR). Datos mínimos por unidad: número, producto, grupo ABO/Rh, fecha de extracción, vencimiento, volumen, centro de origen, pruebas realizadas y modificaciones (irradiado, leucorreducido, etc.). Todo lo importado entra como "pendiente de confirmación" y se verifica unidad por unidad (lectura) antes de ingresar a stock. |
| 09-12-2026 | Conexiones (6) Trazabilidad de envíos | Centros dentro del sistema no requieren envío (misma base de datos). Todo envío queda registrado en ambos extremos: qué se envió, a quién, cuándo y quién lo envió; y quién lo recibió y cuándo (confirmación de recepción, o registro manual de la recepción si el destino está fuera del sistema). Bloque Conexiones cerrado. |
| 09-12-2026 | Preguntas abiertas | Proyecto propio; usuarios: banco/UMT, personal clínico y donantes; instalación en nube y local; inicio con 2 centros (centro de sangre + UMT) y 2 usuarios para validar flujos. |
| 09-12-2026 | Stack | Confirmado: Django + PostgreSQL + HTMX, Docker (nube y local), servicios aparte para conexiones, pruebas automáticas. Primera instalación en un PC de Felipe. |
| 09-12-2026 | Inicio |  Dashboard configurable: panel por defecto según tipo de centro (centro de sangre: donantes y unidades; UMT: peticiones y stock) y cada usuario elige y ordena sus indicadores; cambios auditados. |
| 09-12-2026 | Plan | Plan por etapas 0 a 8 aprobado, con escenario de prueba por etapa, sobre 2 centros y 2 usuarios en el PC Windows de Felipe. |
| 09-12-2026 | Contacto | Una sola opción "Convocatoria": filtros combinables (motivo, grupo/Rh, sexo, edad, última donación, tipo de donante, lugar, canal con consentimiento), reglas automáticas de exclusión, vista previa de quienes cumplen, opción de crearla como colecta en el lugar convocado (dirección, fecha, horario, meta, responsable), invitación por canal y seguimiento (respuestas, citas, asistencia). |
| 09-12-2026 | Donantes | Dos opciones. Registro de donación: buscar por documento (RUN, pasaporte, NIP, IPE…) o crear ficha; fecha y hora de asistencia y motivo (clase y tipo de donación, asociación a convocatoria/colecta); luego elegibilidad, cuestionario, examen, número, extracción y reacciones. Búsqueda de información: por documento, nombre, número de donante o de donación, con ficha e historial completo. |
| 09-12-2026 | Extracción / Analítica | Al grabar la extracción se crean automáticamente, con el número de donación: (1) el producto base en stock en estado En cuarentena y (2) el perfil analítico con sus pruebas, que llega directo a Analítica; ambos definidos en la configuración de cada bolsa o kit. La recepción de tubos es habilitable (control de cantidad entre recolección y laboratorio). Analítica tiene dos opciones: una bandeja única filtrable por sección (inmunohematología, serología, NAT) y Buscar información: por unidad (se lee el tubo y aparece el perfil completo con cabecera: donación, clasificación, estado; y cada prueba con resultado, validación y repeticiones) o por lote (rango de fechas de muestra o rango de correlativos). |
| 09-12-2026 | Unidades | Se quita el submenú "Cuarentena y liberación": el estado de la unidad cambia solo con cada acción registrada (En cuarentena desde la extracción → Pendiente de validar al haber resultados sin validar → Disponible con todo validado y sin reactivos; Bloqueada por reactivo, discrepancia o alerta). Control de calidad queda como habilitable y su submenú solo aparece si la entidad lo habilita. |
| 09-12-2026 | Stock | Dos opciones. Existencias: stock del momento con filtro por cualquier estado, producto, familia y grupo; la ubicación y la temperatura dejan de ser funciones y se muestran como información de cada unidad. Filtro de familia como desplegable (con Todas) desde el catálogo de productos; la ficha destaca el grupo y no repite el historial, que vive en Datos › Trazabilidad (origen y cada proceso del producto). Inventario físico: se elige la familia y se lee cada unidad para ver si sigue contabilizada o ya se descontó del almacén. Al despachar a una UMT o centro externo, la unidad sale del almacén del origen (no se contabiliza) pero conserva toda su información y trazabilidad. |
| 09-12-2026 | Usuarios y perfiles | Cada centro u hospital define sus propios perfiles (el mismo nombre puede repetirse entre centros). En cada perfil se marca qué módulos ve y, dentro de cada uno, qué opciones puede usar; lo que no ve tampoco se abre por enlace directo. A cada persona se le asignan perfiles de su centro (o generales). Inicio lo ven todos; Administración, los perfiles de función Administrador. Todo cambio queda auditado. Los perfiles definen a qué entra cada persona; las reglas del proceso se aplican igual para todos. |
| 09-12-2026 | Pantallas | Las funciones sin construir muestran una vista previa con datos de ejemplo (Convocatoria, Donantes, Analítica, Stock) y sus procesos en orden; cada etapa la reemplaza por la función real. |
| 09-12-2026 | Donantes y Analítica | Búsqueda de donante: la ficha muestra los datos de contacto (dirección, comuna, región, celular, teléfono, correo y canales aceptados) y el historial solo dice si cada donación fue aceptada o rechazada. Bandeja de analítica: se actúa en la misma fila (ingresar resultados en las sin resultado, validar una o varias por validar, resolver las con alerta repitiendo o corrigiendo). Buscar información: un selector por unidad (lectura del tubo) o por lote (la misma zona pasa a filtro por rango de N° de muestra o de fechas). |
| 09-12-2026 | Analítica y usuarios | Bandeja: botón Validar todo (valida las muestras del filtro que ya tienen resultado y están por validar; cada una pasa al estado que corresponde) y un ojo entre Estado y Acción que muestra el perfil analítico completo al pasar el cursor o hacer clic. Cada usuario puede tener su firma (imagen PNG o JPG, hasta 300 KB) cargada en Administración › Usuarios; los informes muestran la firma de quien validó. En la auditoría queda la huella de la imagen. |
| 10-12-2026 | Donantes (Etapa 1) | El donante es único en todo el sistema (todos los centros comparten su ficha), así el intervalo y los rechazos consideran sus donaciones en cualquier centro; cada asistencia pertenece al centro que la atiende. Número de donante DN000001 correlativo. Elegibilidad automática: edad, rechazo vigente, intervalo y máximo anual por sexo de referencia clínica, atención abierta. El examen fuera de rango no deja quedar apto: se registra el rechazo con causa (duración por causa en el catálogo, editable). Valores iniciales MINSAL editables en Parámetros › Donantes (Hb mínima a confirmar con la norma). El cuestionario dinámico configurable queda como siguiente paso de la etapa. |
| 08-12-2026 | Explotación de datos (decisión original) | Módulo propio para listados y estadísticas con múltiples filtros sobre todo lo registrado. Administración queda transversal. |

## Fuentes

- [NGT N°212/2021: Atención y selección de donantes de sangre en sitio fijo y móvil, MINSAL](https://www.minsal.cl/wp-content/uploads/2021/06/NORMA-TECNICA-Atencion-y-seleccion-de-donante-de-sangre-en-sitio-fijo-y-movil-final-02.06.21.pdf)
- [Guía de Buenas Prácticas para la Colecta de Sangre 2024, MINSAL](https://www.minsal.cl/wp-content/uploads/2024/06/GUIA-BUENAS-PRACTICAS-COLECTA-ORD-C21-N814-21.03.24-version-final.pdf)
- [Criterios de interpretación de pruebas de detección en donantes, Ministerio de Sanidad de España](https://www.sanidad.gob.es/profesionales/saludPublica/medicinaTransfusional/acuerdos/docs/Criterios_interpretacion_pruebas_deteccion.pdf)
- [Producción de componentes sanguíneos, Sanidad Naval (basado en norma MINSAL)](https://www.sanidadnaval.cl/wp-content/uploads/2025/06/PRODUCCION-COMPONENTES-SANGUINEOS.pdf)
- [Perfil Paciente MINSAL, Núcleo de Interoperabilidad de Datos (FHIR)](https://build.fhir.org/ig/Minsal-CL/NID/StructureDefinition-MINSALPaciente.html)
- [Guía de implementación CL Core, HL7 Chile](https://build.fhir.org/ig/HL7Chile/clcore_ig/StructureDefinition-CorePacienteCl.html)
- [Estándares de acreditación para bancos de sangre, Superintendencia de Salud](https://www.superdesalud.gob.cl/difusion/572/articles-3314_recurso_8.pdf)
- [RPE N°31: Donación de sangre y terapia transfusional, MINSAL 2026](https://www.minsal.cl/wp-content/uploads/2026/09/31-RPE-Donacion-de-sangre-y-terapia-transfusional.pdf)

- [Manual de uso Delphyn v7.2.1, Secretaría de Salud de Bogotá](https://www.saludcapital.gov.co/Biblioteca%20Manuales/Provisión%20de%20Servicios/MANUAL%20DE%20USO%20Y%20FUNCIONALIDAD%20APLICATIVO%20DELPHYN%20V.7.2.1.pdf)
- [Resumen 510(k) FDA, e-Delphyn Donor](https://fda.gov/media/169859/download)
- [Folleto e-Delphyn 2024, GPI](https://gpigroup.com/app/uploads/2025/03/e-Delphyn_2_2024_ENG_web.pdf)
- [Catálogo e-Delphyn, Grupo Bios](https://grupobios.cl/catalogos/software-y-servicios-informaticos/e-Delphyn.pdf)
