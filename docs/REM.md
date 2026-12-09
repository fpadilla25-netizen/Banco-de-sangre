# REM (MINSAL): requisitos para el sistema

_Análisis propio (8-dic-2026) a partir de la plantilla oficial del MINSAL y la documentación enviada por Felipe. Se omitió el aplicativo incluido. No se copia diseño ni código de otros sistemas._

Los **REM** (Registros Estadísticos Mensuales) son los informes que el MINSAL exige periódicamente. Para un banco de sangre / UMT aplican cuatro:

| REM | Nombre | Qué informa |
|-----|--------|-------------|
| **A11** | Exámenes de pesquisa de enfermedades transmisibles | Tamizaje de donantes: procesados, reactivos y confirmados (sífilis VDRL/RPR, hepatitis B, hepatitis C, Chagas, HTLV-1, VIH con confirmados por ISP). |
| **A17** | Prestaciones de medicina transfusional | Cantidad de procedimientos y exámenes por tipo de atención (cerrada, abierta, urgencia) y previsión (beneficiario / no beneficiario FONASA). |
| **A19a** | Actividades de promoción y prevención | Consejerías VIH en banco de sangre: orientación previa al examen y consejería post test. |
| **A25** | Servicios de sangre | El informe principal: donantes, reacciones, producción, descartes, transformaciones, stock, distribución, transfusiones, reacciones transfusionales, inmunohematología y aféresis. |

**Filtros comunes al generarlos:** Servicio de Salud, centro (solo los que el usuario puede ver, o todos), grupo de lugares de colecta (o todos), fecha de inicio y fin. La cabecera del informe muestra el período. El formato de salida debe respetar la plantilla del ministerio (celdas que no se informen quedan en blanco).

## Contenido por REM

### A11: tamizaje de donantes
- Por **grupo**: donantes de sangre (altruista nuevo, altruista repetido, familiar o reposición) y donantes de órganos/tejidos.
- Por prueba: **procesados, reactivos y confirmados** (incluye repeticiones y confirmatorios); VIH: **confirmados positivos por ISP**.
- Desgloses: **sexo**, **tramos de edad**, **trans**, **pueblos originarios**, **migrantes**.
- Se cuentan también las muestras sin bolsa (tubos / estudios).

### A17: prestaciones
- Por tipo de atención (**cerrada / abierta / urgencia**) y **previsión** (beneficiario / no beneficiario).
- Preparación de componentes; plaquetas por aféresis; sets de exámenes por unidad transfundida; prueba de compatibilidad por unidad de GR.
- Transfusión en adulto, en niño y en **pabellón**; exanguineotransfusión (RN y adulto/niño); autotransfusión con predepósito; **sangría**; hemaféresis manual y con máquina; filtración.
- Exámenes: Coombs directo e indirecto, grupos menores, ABO y Rh, subgrupos, hemoglobina, investigación e identificación de anticuerpos, RPR, VIH, VHB (HBsAg y anti-HBc), VHC, Chagas, HTLV I-II, ELISA antitreponémico.

### A19a: consejerías VIH (donantes)
- Orientación previa al examen y **consejería post test**, por tramos de edad, sexo, trans, pueblos originarios, migrantes.

### A25: servicios de sangre
| Sección | Contenido |
|---------|-----------|
| A.1 | Población donante aceptada: altruista nuevo / repetido / reposición, por edad y sexo. **Días de atención otorgados** y **colectas móviles realizadas**. |
| A.2 | Donantes con **contraindicación transitoria o permanente**, por tipo, edad y sexo. |
| A.3 | **Reacciones adversas a la donación** según clasificación estándar (locales, vasovagales, aféresis, alérgicas, graves, otras), altruista / reposición. |
| B | Unidades que ingresan a producción: **aptas / no aptas** (solo donaciones con volumen suficiente). |
| C | **Producción** por componente y subtipo (GR desplasmatizados, leucorreducidos, con filtro, aféresis; plaquetas estándar, pool, aféresis, con filtro; PFC terapéutico, no terapéutico, aféresis; crioprecipitado). Sin doble conteo. |
| C.1 / C.2 | **Componentes eliminados** por causa, con listas distintas para centro/banco (reactiva, obsolescencia, cadena de frío en almacenamiento o transporte, otros) y UMT (obsolescencia, cadena de frío, devolución por no cumplir estándar, descongelado sin uso, otros). |
| C.3 / C.4 | **Transformaciones**: unidades pediátricas, irradiación, reconstitución, reducción de volumen, desplasmatización, etc. (contar solo la modificación inicial, no las alícuotas posteriores). Componentes distribuibles. |
| C.5 / C.6 | **Insatisfacción de stock**: número de días bajo stock **óptimo** (centro, 7 días) y bajo stock **mínimo** (UMT, 3 días), por grupo O+, A+, B+, O−, A−. |
| D | Componentes **distribuidos o transferidos** por sector de destino: **público, privado, FF.AA.** |
| D.1 | **Transfusiones** (unidades) por componente, **< 15 años / ≥ 15 años** y **estándar / irradiado / filtrado**. |
| E | Demanda de GR: unidades **solicitadas vs despachadas**. |
| F | **Reacciones transfusionales** por tipo (agudas/retardadas, inmunológicas/no inmunológicas) y componente. |
| G.1–G.6 | Inmunohematología en donantes y pacientes: ABO-RhD (incl. **discrepantes**), detección de anticuerpos (donantes, pacientes, **embarazadas**), identificación de anticuerpos por sistema, **pruebas cruzadas** compatibles/incompatibles por edad, **fenotipos** (Rh, Kell, Duffy, Kidd) y **Coombs directo** (poliespecífico, IgG, C3d). |
| H.1 | **Aféresis de donación** por tipo: GR, plaquetas, plasma, leucocitos, **progenitores hematopoyéticos** (periféricos o médula, autólogos o alogénicos), **plasma convaleciente**. |
| H.2 | **Aféresis terapéutica** en pacientes: recambio de GR, recambio plasmático, depleción de GR, plaquetas o leucocitos, fotoféresis. |

## Qué implica para nuestro diseño

**1. Mapeo REM configurable.** Cada valor de nuestros catálogos (productos, causas de descarte, reacciones, pruebas, tipos de donación, lugares de colecta, servicios, previsión, etc.) se asocia en Administración a la línea del REM donde se cuenta. Cuando el MINSAL cambie el formato, se actualiza la configuración y la plantilla, no el programa. Configurar en positivo lo que cambia poco (p. ej. marcar los **puntos fijos** de colecta; el resto se cuenta como colecta móvil).

**2. Datos que debemos capturar** (varios ya estaban; los nuevos van marcados ★):
- Donante: sexo, fecha de nacimiento, tipo (altruista / reposición), **nuevo o repetido** (calculado), ★**trans**, ★**pueblo originario**, ★**país de nacimiento** (migrante).
- Donación: lugar de colecta (fijo / móvil, grupos de lugares), volumen suficiente sí/no, muestra sin bolsa (solo estudio).
- ★**Reacciones adversas del donante** con la clasificación estándar del REM.
- Analítica: inicial, repetición y confirmatorio por prueba; confirmado positivo por ISP.
- ★**Consejería VIH**: orientación previa y consejería post test registradas en la ficha del donante.
- Productos con subtipo y modificaciones (irradiado, filtrado, pediátrico…); causas de descarte separadas para centro/banco y UMT.
- ★**Historial diario de stock** por grupo, para contar los días bajo óptimo y bajo mínimo (C.5/C.6).
- ★**Sector de cada entidad de destino**: público, privado o FF.AA.
- Paciente: edad (< 15 / ≥ 15), ★**embarazada** (sí/no) en la muestra, ★**tipo de atención** del episodio (cerrada / abierta / urgencia), ★**previsión** (beneficiario / no beneficiario), servicio **pabellón**.
- Solicitudes de GR: unidades solicitadas vs despachadas.
- Reacciones transfusionales con la clasificación del REM.
- ★**Aféresis terapéutica y sangría** como procedimientos sobre pacientes.
- ★Tipos de aféresis de donación que incluyan **progenitores hematopoyéticos** y **plasma convaleciente** (al menos para registrarlos y contarlos).

**3. Reportes predefinidos.** A11, A17, A19a y A25 como reportes del catálogo "Oficiales", exportables en el formato de la plantilla del ministerio, programables para envío mensual.

**4. Reglas de conteo** a respetar: no contar dos veces el plasma que pasa a crioprecipitado; en transformaciones contar solo la modificación inicial; en B solo donaciones con volumen suficiente; A11 incluye muestras sin bolsa.


## Decisiones sobre los datos requeridos (09-12-2026)

Los 8 datos que exige el REM fueron aprobados e incorporados. El detalle está en la sección 11 de PROPUESTA.md (filas "REM 1" a "REM 8").
