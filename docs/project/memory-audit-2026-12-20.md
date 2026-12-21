# Auditoría de la memoria técnica de Lux · 20 de diciembre

**Alcance.** Vigencia, cobertura, duplicación y capacidad de relevo de la memoria técnica del proyecto.
**Estado.** Diagnóstico histórico sobre `9111032`. Correcciones del 21/12/2026 en el [seguimiento](#seguimiento). Los apartados originales describen el estado anterior.

## Seguimiento

| Hallazgo | Corrección y comprobación |
| --- | --- |
| M01 | [Publicación](../development/git-workflow.md) comprobada desde un clon nuevo del commit `3df0ac1` de GitHub. Se verificaron instrucciones, memoria, guías, índices, fuentes y respaldos. |
| M02 | [Un driver en servicio](../hardware/drivetrain.md) separado de [cuatro canales opcionales](../hardware/four-channel-drive.md). Se cotejaron los seis archivos, cuatro sentidos, neutro, rampa y grupos PWM con las fuentes. |
| M03 | [Recuperación ordenada](../installation/recovery.md) con importación STT y TTS antes de preparar la entrega. Con los respaldos reales se reconstruyó el catálogo y se leyeron HiTZ Q8 y Pocket Lola. |
| M04 | [Procedimiento por fecha](operational-memory.md#actualizar-la-memoria-por-fecha) probado con el 20/12. Se distinguieron 13 commits, material local, decisiones por chat y versión instalada. |
| M05 | Raíz anterior, Engram y estado antiguo de Git identificados como historia. Se verificó la presencia de `7aade46` en la rama remota y se actualizaron los [criterios de compra](../hardware/purchases.md#criterios-de-selección). |
| M06 | [Placas y transporte](../installation/pico.md) contrastados con el historial. Instalación del 12 en RP2350, OTG del 17 en WH y Wi-Fi del 19 en RP2350 alimentada por PC. |
| M07 | Entorno Windows recreado con pyserial 3.5. [Lanzador de banco](../../experiments/pico-wh/README.md) probado con puertos simulados. Sin emparejamiento, identidad vacía o identidad del robot se detuvo antes de abrir el puerto. |
| M08 | [Activación](../luxos/voice-activation.md) separada del plan histórico. API consultada el 20 y el 21, respuesta única y pausa de cinco segundos. [Cuatro tomas recuperadas](../experiments/usb-audio-piper.md#tomas-recuperadas-del-20122026) sin recorte. |
| M09 | [Cobertura por paquete](../installation/recovery.md#qué-necesita-cada-parte). Cinco archivos del personaje comprobados y copia independiente en Windows de la configuración. Las 13 entradas coincidieron. Se restauraron 12 en el ensayo, excluyendo el bloqueo temporal. |
| M10 | [GP14](../experiments/push-to-talk-button.md#gp14-sin-pulsador) con método, fecha, lecturas y estado al terminar. La lección sobre continuidad de masa quedó en banco sin atribuir a Lux un ensayo externo. |
| M11 | Reparadas las dos anclas y ampliado el [validador](../development/testing.md#comprobación-documental). Las regresiones cubren fragmentos, índices, ausencias, duplicados y respaldos opcionales. |
| M12 | Se acortó la memoria y se comprobaron rutas directas a audio, placa, pedidos, recuperación y actualización por fecha. El [segundo Cytron](decisions/002-dual-cytron.md) ya está en casa y permanece guardado. |

**Prueba de relevo del 21/12.** El clon de GitHub contenía los 94 Markdown, 147 fragmentos válidos y 162 entradas del catálogo. Coincidieron las 67 fuentes del espejo. Se verificaron las cuatro copias de estado y se materializó la completa con `git lfs checkout`, reutilizando el objeto de caché local tras cotejar su SHA-256 con el puntero remoto. El [ensayo](../installation/recovery.md#ensayo-sin-conexión) con `--character-only` terminó con las dos bases, el perfil, 65 recursos y las preferencias esperadas. El clon quedó limpio. Esta pasada no prueba la descarga en frío de los 1,74 GB. Para recuperar los ajustes de Govee, palmadas y enlace Pico sigue haciendo falta la copia externa independiente.

En Windows se verificaron las bases, perfil, preferencias, modelos e inventarios. En Linux pasaron diez pruebas de preparación y cotejo con datos ficticios en un directorio aislado. La construcción temporal en Pi 5 pasó ocho pruebas de despliegue y 84 de aplicación, comprobaciones del panel e integridad. Se mantuvieron versión, cuatro procesos y preferencias. No se reinstaló la Pi ni se actuó sobre la Pico.

## Diagnóstico original del 20 de diciembre

## Conclusión

La memoria de Lux ya tiene un mapa completo y una política de lectura selectiva. El punto débil es el traspaso entre fuentes. Hay información buena en Windows que el siguiente agente no recibiría al clonar, y algunas guías enlazadas como operativas todavía mezclan tres generaciones del proyecto. Dos ejemplos tienen consecuencias concretas: escoger la Pico equivocada para retomar la tracción y seguir una receta de recuperación que no prepara todos los motores de voz antes de validar la entrega.

| Prioridad | Hallazgos |
| --- | ---: |
| P0 · Crítica | 0 |
| P1 · Alta | 3 |
| P2 · Media | 8 |
| P3 · Baja | 1 |

P1 se reserva para un fallo verificable en una ruta que otra persona o agente seguiría. La prioridad indica el impacto si se sigue esa ruta. Por ejemplo, la limitación del clon solo afecta a un relevo que parta del remoto.

## Cobertura y método

Se adaptó la skill de auditoría a documentación. Primero se cartografiaron las fuentes y luego se revisaron coherencia entre fichas, vigencia de voz y recuperación, y organización y coste de lectura. El inventario inicial terminó. Los tres subagentes de revisión llegaron a aportar hallazgos antes de alcanzar su límite de uso. La síntesis verificó las referencias de forma independiente y descartó los falsos positivos.

Se cotejaron [memoria de relevo](operational-memory.md), [AGENTS.md](../../AGENTS.md), [mapa](../../llms.txt), [índice](../README.md), [estado](current-state.md), [pendientes](backlog.md), decisiones, fichas, históricos, la auditoría anterior y las notas locales de Codex relacionadas con Lux. Se usaron Git, los manifiestos de respaldo y el código de los cargadores solo para comprobar afirmaciones documentales. No se inspeccionó el contenido de las conversaciones, el perfil ni las credenciales del personaje. Las comprobaciones de la Pi fueron de lectura.

| Comprobación | Resultado antes de añadir este informe |
| --- | --- |
| Documentos y catálogo | 92 Markdown comprobados por `tools/check_docs.py`. Las 154 entradas de `llms.txt` coincidían con el inventario inicial, sin rutas rotas. |
| Fragmentos Markdown | 68 fragmentos locales cotejados con títulos o identificadores explícitos. Dos rotos, ambos en la auditoría documental anterior. `#seguimiento` sí existe en la auditoría de voz. |
| Pi 5 | `lux.local` responde por SSH, hostname `lux`, Avahi activo y cuatro unidades de Lux activas. La versión activa es `20261220-174547-ba9a203bc34d`. |
| Preferencias efectivas | Clásico activo, invocación activa, HiTZ Q8, Pocket TTS · Lola, avisos automáticos, pausa al hablar de 5 s y seguimiento `0` (respuesta única). Lectura de la API. |
| GitHub | `main` en `9111032`, repo privado y descripción actualizada a Pico 2 W. El árbol documental de relevo tiene cambios locales adicionales. |
| Personaje | Los cinco archivos locales coinciden con la longitud y el SHA-256 de sus manifiestos. Cada manifiesto registra dos SQLite verificadas en la copia original. El espejo de 67 fuentes coincide. Esto no acredita una recuperación desde una tarjeta nueva. |

## Relevo y ejecución de las guías

### M01 · P1 · Un clon actual pierde el material de relevo

**Complejidad baja. Validez alta.** En Windows existen `llms.txt`, `operational-memory.md` y la auditoría documental anterior como archivos sin seguimiento, junto con cambios de reglas y fichas. Ninguna de esas tres rutas está en el árbol de `origin/main`. El AGENTS del remoto sigue reflejando la política anterior del personaje. Ver [flujo Git](../development/git-workflow.md) y [política del personaje](../../character/README.md#respaldo-en-el-repositorio-privado).

**Impacto.** Un agente que trabaje en este Windows sí puede consultar el conjunto. Si empieza desde GitHub, no tiene el mapa para localizarlo ni las últimas instrucciones sobre publicación privada. **Corrección.** Al entregar el relevo, registrar la documentación revisada como conjunto y comprobar el destino que vaya a usar el agente. Si es un clon, comprobar los archivos y enlaces en su revisión remota después de la publicación solicitada. No confundir la entrega documental con un despliegue de la Pi.

### M02 · P1 · La guía de tracción conserva instrucciones accionables para la placa equivocada

**Complejidad media. Validez alta.** [AGENTS](../../AGENTS.md#límites-operativos), la [decisión 001](decisions/001-controller-roles.md) y la fase 2 de [tracción](../hardware/four-channel-drive.md#fase-2--pico-2-w-identificada-y-tracción-sin-alimentación) sitúan Lux en la Pico 2 W. Sin embargo, la lista de reanudación dice «Identificar WH» en la línea 489, la calibración asigna funciones a la WH en la 341 y la tabla PWM explica la asignación del RP2040 en las líneas 87 y 104. El resumen de firmware de la línea 141 conserva cuatro archivos, mientras que el instalador declara seis. La línea 5 aún propone la primera prueba en suelo pese al registro de marcha con RP2350 de la línea 531.

**Impacto.** Un agente que entra por la lista de avance puede preparar la placa de banco o tratar un plan de dos drivers como montaje actual. **Corrección.** Dividir la guía en receta vigente de Pico 2 W con un Cytron, futura puesta en marcha con dos y registro fechado de la WH. **Validación.** Recorrer desde AGENTS el caso «retomar tracción» y llegar a la placa, manifiesto, limitaciones y prueba pendiente correctos antes de abrir un puerto. Mantener el historial RP2040 y el detalle del montaje tal como se probaron.

### M03 · P1 · La secuencia de recuperación no prepara todos los recursos necesarios

**Complejidad media. Validez alta.** La [guía de recuperación](../installation/recovery.md) pasa de bootstrap y restauración a `prepare` y `first`. STT adicional queda en un apartado al final. La importación TTS está en otra ficha, [distribución Pi](../architecture/pi5-layout.md#síntesis-local-v1). El bootstrap base instala Whisper Base, Piper, visión, la pista y el detector de invocación. En cambio, `deploy/pi5/stage.sh:26` copia los manifiestos STT, `deploy/pi5/deploy.py:31` ejecuta la comprobación en `prepare` y `verify.py:116–132` exige los seis recursos fijados. `first` comprueba también datos y preferencias. `verify.py:77–82` rechaza Pocket Lola si su catálogo no está disponible.

**Impacto.** En una tarjeta nueva, la secuencia numerada puede detenerse por recursos STT ausentes antes de llegar al primer arranque. Incluso con STT preparado, una copia con la selección Pocket Lola requiere el catálogo de TTS. La Pi actual pasó las consultas de estado. **Corrección.** Enlazar e insertar en orden la importación de recursos requeridos y el cotejo de las preferencias restauradas. **Validación.** Reproducir la precomprobación en un destino aislado o simulado con HiTZ y Pocket antes de dar la receta por reproducible. Una migración física solo se plantea si José Antonio compra otra microSD y decide hacerla. La actual queda intacta.

## Qué falta y qué ha perdido vigencia

### M04 · P2 · Falta el procedimiento para actualizar la memoria por fecha

**Complejidad baja. Validez alta.** [Memoria de relevo](operational-memory.md) declara como corte el 20, pero el cierre anuncia un índice futuro aunque `llms.txt` ya existe y [AGENTS](../../AGENTS.md#cuándo-consultar-llmstxt) lo cita. Tampoco distingue explícitamente el corte de hechos, la última edición documental, la revisión de Git local, la publicada y la que se ejecuta en la Pi.

**Impacto.** «Actualízame lo del día 20» aún depende de que el agente decida qué intervalo, chat y árbol consultar. Git por sí solo omitiría decisiones por chat, resultados físicos y cambios locales sin commit. **Corrección.** Añadir cuando se pida un procedimiento breve que tome fecha o intervalo y zona horaria, coteje chat disponible, commits, cambios locales y observaciones verificadas, y actualice cada dato en su fuente sin duplicarlo. Terminar con qué cambió y qué queda sin evidencia. **Validación.** Ensayar con un caso que combine una decisión del usuario, un cambio sin commit y una versión desplegada antigua. Esta pieza se aplazó expresamente y la auditoría solo delimita el requisito.

### M05 · P2 · Hay recuerdos de Codex correctos como historia y engañosos como estado actual

**Complejidad baja. Validez alta.** Las notas de banco del 5 y 7 de diciembre citan `D:\Pico\LuxOS`, Engram y rutas anteriores. El bloque de tracción de Codex da `7aade46` como local y sin publicar. `git merge-base --is-ancestor 7aade46 origin/main` confirmó que hoy sí está en el remoto. La misma nota conserva una regla de publicación más restrictiva que la autorización posterior para el repositorio privado. Los grupos de compras mantienen productos, tiendas y precios de una consulta pasada.

**Impacto.** Trasladar esas notas literalmente resucitaría rutas, reglas y estados supersedidos. **Corrección.** Extraer las lecciones, por ejemplo comprobar stock real, venta a particulares y precio final antes de recomendar una tienda. Conservar origen y fecha cuando aporten contexto. La resolución vigente de los roles, la publicación y los mandos queda en el repositorio. **Validación.** Buscar referencias a la raíz anterior, Engram y «sin publicar» en el paquete de relevo. Si aparecen, deben estar fechadas como historia. La auditoría no cambia los archivos de memoria de Codex.

### M06 · P2 · Dos hechos de banco se heredaron con la placa equivocada

**Complejidad baja. Validez alta.** El [README de banco](../../experiments/pico-wh/README.md) declara una instalación del 12/12 en su cabecera actual de la WH. Su histórico y Git muestran que esa instalación documentada fue en la RP2350. El [estado actual](current-state.md#dónde-retomar) atribuye la prueba de alimentación por POCO F7 a Pico 2 W. El registro de [transferencia](../installation/pico.md) y la prueba en suelo del 17 acreditan OTG con la WH. La prueba Wi-Fi de la nueva placa citada en instalación se hizo con la RP2350 conectada al PC.

**Impacto.** Se confunden una asignación vigente, un arranque histórico y una configuración física verificada. **Corrección.** Separar la instalación del 12 y el ensayo OTG de la WH de los pasos de la RP2350. Si falta evidencia del modelo concreto, decir qué se verificará cuando toque. **Validación.** Una búsqueda por fecha, chip y transporte debe devolver el mismo montaje en estado, ficha de instalación y banco.

### M07 · P2 · Las recetas de banco dependen del entorno existente sin explicarlo del todo

**Complejidad baja. Validez alta.** La [guía de Pico](../installation/pico.md) invoca `.venv-pico\Scripts\python.exe` en Windows sin receta para recrear ese entorno. La [ficha BMP180](../experiments/bmp180-barometer.md) indica copiar el ensayo y contar con pyserial. Su lanzador además exige poder leer la identidad emparejada del robot antes de abrir el puerto y necesita el resto del árbol para las opciones táctil y sonido, según `experiments/pico-wh/sensors/bmp180/run_on_pi.py:114–132`. El [README archivado de Pico Clima](../../archive/experiments/pico-climate/README.md) sugiere RP2350 al repetir la prueba, mientras la ficha de banco indica WH.

**Impacto.** El agente puede llegar a un equipo limpio con una placa correcta y un procedimiento que falla por un requisito omitido. **Corrección.** Documentar cómo preparar el intérprete Windows, las precondiciones del lanzador y qué directorios acompañan a cada opción. En el archivo histórico, remitir a la asignación vigente antes de repetir. **Validación.** Seguir la receta desde un checkout sin entorno local y comprobar que el paso de seguridad sigue rechazando la placa del robot. No sortear el emparejamiento para hacer pasar la prueba.

### M08 · P2 · Faltan vínculos entre lo observado en voz y cómo retomar su evaluación

**Complejidad baja. Validez alta en documentación.** [Estado](current-state.md) registra el motor y la pausa, pero omite el modo de seguimiento observado, que ahora es respuesta única. [Activación](../luxos/voice-activation.md) intercala reglas de primera versión y diseño con funcionamiento vigente. La [memoria](operational-memory.md#conversación-micro-y-reproducción) recoge la petición de comprobar saturación, ganancia y AGC. El [backlog](backlog.md#latencia-de-conversación-clásica) pide voz espontánea, pero no enlaza una ficha con resultados o falta de resultados de esa comprobación de captura.

**Impacto.** Al retomar, un agente puede atribuir a STT o latencia un síntoma de ganancia, o asumir que Lux sigue escuchando tras responder con la configuración que hoy está en respuesta única. **Corrección.** Registrar fecha y valores de seguimiento y pausa por separado. Separar configuración vigente, hipótesis y resultado de pruebas de micro. Para evaluar con voz real, anotar qué modelo estaba cargado y distinguir umbral final de captura, transcripción, generación y salida. **Validación.** Contrastar las dos preferencias con la API y enlazar resultados si se recuperan. Hasta disponer de mediciones, no etiquetar AGC o saturación como causa probada.

### M09 · P2 · La copia del personaje y la copia integral de configuración tienen alcances distintos

**Complejidad baja. Validez alta.** [Recuperación](../installation/recovery.md) ya reclama copia externa de configuración integral. [Servicios](../installation/services.md) remite el respaldo exterior a la carpeta del personaje. `character/tools/snapshot_pi.py:58–69` enumera las rutas que incluye. No equivale al árbol `config/` entero descrito en la [distribución](../architecture/configuration.md). Por ejemplo, otros archivos pueden contener emparejamiento Pico o configuración de Govee. El respaldo local de `config` se guarda en la Pi.

**Impacto.** Es fácil interpretar «personaje completo» como «copia completa de toda la Pi» y descubrir un ajuste ausente al recuperar otra capacidad. Las cinco copias verificadas son válidas dentro de su alcance. **Corrección.** Añadir a la receta un mapa de cobertura por paquete y cómo cotejar una copia privada independiente de los ajustes necesarios cuando se planee migrar. **Validación.** Comparar rutas esperadas con manifiestos, sin imprimir valores privados. Esta corrección no cambia la política de GitHub que decidió el propietario.

### M10 · P2 · Algunas evidencias recuperadas todavía están enterradas en la memoria general

**Complejidad baja. Validez alta para GP14 y condicionada para otros casos.** El resultado de entrada flotante 18/25, pull-down 0/25 y pull-up 25/25 solo está en [Memoria](operational-memory.md#banco-percepción-y-panel), aunque la ruta temática del [pulsador](../experiments/push-to-talk-button.md) es por donde se busca GP14. La memoria externa también ofrece una prueba de buzzer por PWM con fallo de GND en la ranura de la protoboard que no tiene ficha en Lux. Su contexto es una sesión de electrónica en Windows. No se acreditó que fuese un experimento de Lux.

**Impacto.** Con la política selectiva, dos agentes pueden encontrar evidencia distinta al diagnosticar el mismo pin. **Corrección.** Llevar el ensayo GP14 y su límite a la ficha correspondiente y dejar una referencia en la memoria general. Para el buzzer, incorporar solo la lección de continuidad común si sirve al banco, o una ficha fechada si se confirma su pertenencia. **Validación.** Desde el índice de experimentos se debe poder llegar a método, observación y restauración sin cargar todo el documento de relevo.

### M11 · P2 · El comprobador deja pasar anclas rotas y no garantiza que el mapa siga completo

**Complejidad baja. Validez alta.** [Auditoría documental anterior](documentation-audit-2026-12-20.md) conserva en las líneas 13 y 18 anclas de títulos ya renombrados en tracción y backlog. [Comprobador](../../tools/check_docs.py) aparta los fragmentos y recorre Markdown, mientras que la regla de mantener el catálogo está solo en [llms.txt](../../llms.txt). La comprobación independiente sí dio cobertura completa en el corte inicial.

**Impacto.** Un enlace puede abrir el archivo correcto y dejar al agente al principio de 531 líneas, y una futura ficha podría pasar las pruebas sin una entrada en el mapa. **Corrección.** Reparar esos destinos y añadir validación de fragmentos locales y de cobertura de `llms.txt`, respetando los respaldos locales opcionales. Registrar la comprobación junto al comando habitual para que se aplique cada vez que nazca, se mueva o retire una ficha. **Validación.** Una prueba negativa de ancla renombrada y otra de documento sin entrada deben fallar. El ancla explícita `#seguimiento` de la auditoría de voz debe seguir pasando.

## Qué sobra en la carga habitual y qué conviene conservar

### M12 · P3 · Los resúmenes fechados necesitan un recorte selectivo y etiquetas más visibles

**Complejidad baja. Validez alta.** [Memoria técnica](operational-memory.md) repite en detalle pasos de SSH, cableado de audio, inventario de modelos, funciones de tracción y compras que ya tienen una ficha mantenida. Compras anuncia estado al 16 en la cabecera y en la tabla, con confirmación más reciente al 20 al final. La auditoría anterior narra huecos de audio y SSH que ya se corrigieron, y solo explica al final que conserva el diagnóstico de aquella pasada.

**Impacto.** Una consulta parcial puede leer el estado antiguo antes de encontrar su fecha o resolución. Cargar siempre `llms.txt` y memoria general sumaría unas 6.790 palabras antes de abrir la ficha del encargo. **Corrección.** Conservar en la memoria el motivo, el error que se aprendió a evitar y el enlace directo al punto operativo. Poner fecha y vigencia en las primeras líneas de documentos que han recibido una corrección posterior. Mantener separado AGENTS como reglas, el índice breve como entrada por pregunta y `llms.txt` como catálogo. **Validación.** Ensayar al menos tres consultas de relevo, una sobre audio, otra sobre placa y otra sobre compras. Cada una debe llegar al dato mediante la ruta corta, sin leer las otras dos áreas.

## Cuestiones por confirmar al cierre del diagnóstico original

- **Tracción.** La marcha con RP2350 fue confirmada por el propietario. USB de datos en Linux con esa placa, parada física ante pérdida de mando y rearme bajo carga conservan sus propios estados pendientes de validación.
- **Compras.** El día 20 aún constaban tres envíos en camino. El [registro actualizado](../hardware/purchases.md) incluye la recepción posterior del segundo Cytron. No convertir plazos estimados en entregas.
- **Voz.** Después del diagnóstico se localizaron las cuatro mediciones. Queda por aislar la adaptación de la ganancia después de una frase fuerte. La decisión final de motores y limpieza posterior depende de evaluación con el usuario.
- **Agenda archivada.** El modo de comandos locales sin IA, el control por voz tras incorporar UPS, la administración de servicios y el apagado web siguen localizables en la [agenda](../../archive/documents/agenda-2026-12-18.md). Se archivó a petición del usuario. Mantenerlos consultables como propuestas históricas sin reabrirlos como encargos activos.

## Orden de corrección

1. Resolver las instrucciones incompatibles de tracción y completar la secuencia de recursos de recuperación.
2. Dejar el procedimiento de actualización por fecha y la fuente de cada dato donde el agente vaya a consultarlos.
3. Llevar a sus fichas los resultados que hoy están enterrados, ajustar etiquetas históricas y reparar las anclas.
4. Verificar el paquete de relevo en el destino que vaya a usar el siguiente agente, cuando el propietario decida actualizarlo o publicarlo.

Las decisiones, fichas de pruebas y copias verificadas tienen valor. El trabajo es mejorar cómo se llega a ellas y cómo se reconoce su alcance. La primera pasada se limitó al diagnóstico. Para el resultado posterior consultar el [seguimiento](#seguimiento).
