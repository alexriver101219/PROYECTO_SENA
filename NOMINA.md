# Desprendible de nómina de SESHA

En Documentos, el empleado selecciona un mes y una **quincena finalizada** y descarga un PDF con su identidad autenticada, documento, correo, cargo, área, fecha de ingreso, programación y logo de SESHA. El servidor obtiene el perfil vinculado desde MongoDB; el cliente solo envía mes y quincena. Un administrador no tiene una asignación salarial de empleado.

Los valores indicados por el propietario son **netos mensuales**. La asignación mensual aparece en la parte superior; cada quincena conserva la mitad de ese neto. Para Laura corresponden **3.200.000 mensuales y 1.600.000 quincenales**. El devengado se calcula desde el neto de la quincena; no se presenta como un básico contractual leído de MongoDB.

Desde la corrección del **2 de diciembre de 2026**, salud y pensión se calculan al **4 % cada una sobre el devengado de cada quincena**, con redondeo individual al peso. Se elige una base entera que satisfaga exactamente `devengado - salud - pensión = neto`, sin ajustes ficticios ni dobles descuentos. Para Laura: devengado quincenal **1.739.130**, salud **69.565**, pensión **69.565**, deducciones **139.130** y total a pagar **1.600.000 COP**. Las mismas columnas aparecen en Documentos y en el PDF. Los netos mensuales preestablecidos se conservan.

El 4 % de salud y el 4 % de pensión se aplican en **ambas quincenas**; no se dividen nuevamente entre dos. El comprobante muestra la base calculada y el redondeo; no genera una planilla PILA ni confirma transferencias bancarias. El informe técnico, el manual, la presentación en PowerPoint y PDF, las notas, la guía y el ZIP incorporan la [corrección publicada en Pages](https://alexriver101219.github.io/PROYECTO_SENA/actualizaciones/2026-12-02/nomina.html). Sus enlaces conservan el directorio original del 15/11/2026; los documentos identifican la revisión del 02/12/2026. Las evidencias históricas de calidad conservan sus fechas y resultados.

| Cargo o grupo | Neto mensual COP | Programación |
| --- | ---: | --- |
| Guarda de seguridad | 2.600.000 | 2x2x2 |
| Supervisor / supervisor de medios tecnológicos | 3.200.000 | 2x2x2 |
| Guarda canino | 2.800.000 | 2x2x2 |
| Escolta de mercancías | 3.200.000 | 2x2x2 |
| Escolta VIP | 3.500.000 | 2x2x2 |
| Coordinador de operaciones | 4.500.000 | 2x2x2 |
| Coordinador de escoltas | 4.600.000 | 2x2x2 |
| Operador de medios tecnológicos | 2.900.000 | 2x2x2 |
| Asistente administrativo, auxiliar de almacén, auxiliar de operaciones, analista de talento humano | 2.000.000 | Lunes a viernes |
| Técnico de medios tecnológicos, auxiliar de tecnología | 2.200.000 | Lunes a viernes |
| Tecnólogo de medios tecnológicos | 2.500.000 | Lunes a viernes |

La primera quincena comprende del día 1 al 15 y la segunda del 16 al último día calendario del mes, incluidos febrero y años bisiestos. Se ofrece por defecto la última quincena cerrada según America/Bogota. El servidor rechaza cortes que aún no terminan; el 15/11/2026 se permite 1–15 de noviembre y se rechaza 16–30 de noviembre. Las quincenas con ingreso del empleado a mitad del período requieren revisión de los días trabajados; no se paga automáticamente una quincena completa.

El ciclo 2x2x2 consiste en dos días diurnos de 12 horas, dos noches de 12 horas y dos días completos de descanso. Es una descripción de la programación por cargo, sin inventar fechas o asistencia. La liquidación no incluye recargos, horas extra, auxilios o novedades. Se utiliza la asignación actual del cargo, sin salarios históricos congelados.

El medio de pago informado por el propietario es **transferencia bancaria a la cuenta del empleado en Bancolombia**. Se muestra en pantalla y PDF, sin números de cuenta, referencias ni fechas de transacción inventadas. No existe integración con el banco ni confirmación automática de que se haya realizado una transferencia. La descarga no mueve dinero ni registra un pago verificado.

La tabla está en `backend/config/payroll.js`. Los cargos desconocidos requieren revisión administrativa y no reciben un valor por aproximación. El catálogo permite registrar tecnólogos. La consulta agregada previa de producción cubrió los cargos de los 151 empleados existentes.

`GET /api/documentos/nomina?period=YYYY-MM&half=1` devuelve la liquidación de la sesión; `GET /api/documentos/nomina/pdf?period=YYYY-MM&half=1` entrega el PDF privado (usar `half=2` para la segunda quincena). El nombre de archivo incluye `Q1` o `Q2`. Ambas rutas requieren JWT válido y cuenta/perfil activos. Rechazan parámetros de identidad o importes, quincenas inválidas o no finalizadas y períodos anteriores al ingreso. No crean registros de pago ni modifican usuarios, documentos de identidad o contraseñas. Las respuestas usan `Cache-Control: no-store`.
