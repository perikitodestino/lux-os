# Auditoría de conversación de Lux · 19 de diciembre de 2026

**Alcance.** Historias largas, invocación por voz, control web, reconocimiento, memoria del personaje, respuesta progresiva, Piper, GPT Live y recuperación en la Pi 5.
**Estado.** Diagnóstico de la revisión `69a4f6a`. **Corrección autorizada después de la auditoría.** [Seguimiento](#seguimiento). Ningún cambio funcional, despliegue, reinicio ni cambio de preferencias en esta auditoría.

## Lectura rápida

**La explicación más sólida de las dos historias perdidas es el descarte de la captura al minuto, antes de entregar el turno a conversación.** Los dos intervalos del diario y el contenido estructural de SQLite encajan con esa ruta. He reproducido el descarte en el código instalado. El diario no contiene el instante exacto en que empezó cada relato ni el motivo específico del vencimiento. No permite demostrar qué se dijo en cada segundo.

El riesgo más importante al corregirlo sería limitarse a borrar el contador. Hay que poder **contar una historia larga, hacer pausas, terminarla una sola vez y saber si Lux la ha recibido**. La captura, el reconocimiento, la respuesta generada y lo que se ha llegado a escuchar tienen fallos diferentes.

| Para decidir | Leer primero |
| --- | --- |
| Qué ocurrió y por qué 5 s no lo evitaban | [Cronología](#cronologia) y [A01–A06](#captura) |
| Cómo admitir relatos largos con los cinco modelos | [Pruebas de audio](#audio) y [B01–B04](#reconocimiento) |
| Qué puede quedar mal en los recuerdos y en «reintenta» | [M01–M07](#memoria) |
| Cuándo la respuesta se corta o figura como completa sin sonar | [R01–R04](#respuesta) |
| Qué pasa al usar el panel, cambiar de modo o perder la pestaña | [W01–W04](#panel) y [L01–L02](#live) |
| Qué puede fallar en una reinstalación o cambio de disco | [D01–D03](#recuperacion) |
| Qué cambios autorizar y cómo comprobarlos | [Orden de trabajo](#plan) y [criterios de aceptación](#aceptacion) |

### Prioridad, evidencia y alcance

- **P0** afecta al núcleo del sistema o puede provocar pérdida de datos. **P1** rompe el contrato de un turno, de la memoria o del control. **P2** afecta a robustez, mantenimiento, observabilidad o casos acotados.
- **Reproducido** significa ejecución controlada sobre la ruta indicada. Un doble sustituye una fuente, por ejemplo el micrófono, la red o el altavoz. **Observado** identifica evidencia del sistema activo. **Inspección** significa que existe la ruta en el código, sin atribuirle un incidente real.
- La confianza se refiere al fallo descrito. El esfuerzo incluye cubrirlo con pruebas. Las soluciones son propuestas, no decisiones de implementación.

| Prioridad | Identificadores | Total |
| --- | --- | ---: |
| P0 | A01, M01 | 2 |
| P1 | A02, A03, A04, A05, B01, B02, B03, M02, M03, M04, M05, R01, R02, W01, W02, W03, L01, D01 | 18 |
| P2 | A06, B04, M06, M07, R03, R04, W04, L02, D02, D03 | 10 |

Las referencias de línea corresponden al commit `69a4f6aac86a85f735cdf647a60b8e289e90aa10`. Para abreviar, **C** es [luxos/pi5/modules/conversation](../../luxos/pi5/modules/conversation), **E** es [luxos/pi5/modules/listening](../../luxos/pi5/modules/listening), **W** es [luxos/web/src](../../luxos/web/src) y **D** es [deploy/pi5](../../deploy/pi5). Las rutas de otros directorios se dan desde la raíz de Lux.

<a id="cronologia"></a>
## Cronología de los dos intentos

Pi 5, hora local de Sevilla, 19 de diciembre. Se cotejaron el diario del proceso de voz, las marcas UTC de los turnos y el flujo de control. Se omiten los textos privados.

| Hora local | Evidencia |
| --- | --- |
| 15:22:16–15:22:18 | Selección de Faster Whisper. |
| 15:22:26–15:22:57 | Turnos 67 a 69 registrados, incluida la intención de narrar una historia. |
| 15:23:00 | Termina la salida de voz inmediatamente anterior al primer relato. |
| 15:24:01 | Excepción en `Wake.resume`. Han pasado 61 s desde la salida. Falta una entrega de ese relato al trabajador. |
| 15:25:24 | Turno 70 registrado. El usuario anuncia el segundo intento. |
| 15:25:28 | Termina la respuesta de Lux. |
| 15:26:32 | Misma excepción. Han pasado 64 s desde la salida. Tampoco consta entrega del segundo relato. |

Los 61 y 64 segundos incluyen el tiempo que pudo transcurrir antes de empezar a hablar. **El límite medido es de 60 s de segmento**, incluido su silencio final. El código aplica el límite tanto a una petición unida a «Lux» como a una continuación. La pulsación web tiene otra vía.

Se observaron **seis** excepciones `AttributeError: 'str' object has no attribute 'done'` en el mismo proceso. Tres aparecieron aproximadamente 10–11 s después de terminar una respuesta y tres aproximadamente 62, 61 y 64 s después. La primera serie es compatible con esperar al usuario en silencio. La excepción por sí sola no distingue ambos casos.

En la comprobación de solo lectura había 70 turnos en la base activa. Los dos pendientes utilizables eran anteriores al incidente. **«Reintenta» no recupera los dos relatos** y, con el estado observado, puede elegir una pregunta antigua. No se hallaron audios de los relatos en el área de trabajo de voz. Tampoco se encontró evidencia de un fallo de GPT o de Piper durante esos dos intervalos.

### Ruta que sigue una intervención

```text
Clásico por voz     arecord → Silero/Vosk → Segment → Wake.listen ─┐
Clásico por web     navegador → Astro → socket → VoiceInput ───────┤
                                                                 ↓
              captura → STT seleccionado → TurnWorker → Dialogue + SQLite
                                              ↓                 ↓
                                     avisos locales      respuesta por SSE
                                              └────→ Piper → PipeWire
GPT Live            web → VoiceInput → LiveButton → sesión y audio bidireccional
```

El detector genera eventos. El audio pendiente vive en un directorio temporal. El reconocimiento puede trabajar antes del cierre, pero `Dialogue.reply` solo recibe un texto final aceptado. La llamada a `Memory.begin` ocurre todavía después. Si se destruye la captura antes, no hay una fila pendiente que permita reintentarla.

<a id="captura"></a>
## A · Captura e invocación

### A01 · El minuto cancela incluso una frase en curso

**P0 · Reproducido y correlacionado con el incidente · Confianza alta · Esfuerzo alto.**

**Ubicación.** C/detector.py:103–146, C/wake.py:185–222, C/service.py:39–55. Véase también el [límite histórico](voice-activation.md).

**Evidencia e impacto.** El detector cuenta bloques de 32 ms desde la primera voz. A los 1.875 bloques devuelve `timeout` antes de comprobar el silencio final. `listen` sale y su `finally` limpia la captura sin llamar a `submit`. El plan antiguo contemplaba un límite con aviso de cancelación. La versión instalada no avisa y el requisito actual pide conversación extensa.

| Entrada simulada con pausa elegida de 5 s | Evento | Entregas al trabajador |
| --- | --- | ---: |
| 1.717 bloques hablados (54,944 s) y 157 de silencio | `turn` en el bloque 1.874 | 1 |
| 1.718 hablados (54,976 s) y 157 de silencio | `timeout` en el bloque 1.875 | 0 |
| 60 s sin una sola pausa | `timeout` aunque sigue habiendo voz | 0 |
| 288 s programados de voz continua | La captura se interrumpe al minuto | 0 |

La diferencia entre éxito y descarte en las dos primeras filas es de **32 ms**. Con 5 s de pausa se necesitan 157 bloques de silencio, equivalentes a 5,024 s. No es un fallo del selector.

**Corrección propuesta.** Separar la espera de comienzo, el silencio final y los límites de recursos. Durante el habla, cerrar **bloques internos de audio** sin cerrar el turno. Unirlos al terminar con una única entrega al diálogo. Controlar memoria, espacio y progreso. Ante un fallo real, indicar qué pasó y permitir recuperación limitada del turno aceptado, sin guardar ambiente ni enviar un fragmento como si fuera el relato completo. Coordinar con B01–B03 antes de quitar el tope.

**Validación.** Las cuatro filas, 59,9/60/60,1 s y relatos de 2, 5, 10 y 20 min. Repetir con invocación y seguimiento, pausas de 1 a 5 s y marcadores al principio, centro y final. Exigir una sola consulta, ningún corte por edad y cancelación explícita que sí descarte.

### A02 · Terminar por silencio lanza una excepción

**P1 · Observado y reproducido · Confianza alta · Esfuerzo bajo.**

**Ubicación.** C/wake.py:109–146, 202–213 y C/detector.py:110–114, 141–142.

**Evidencia e impacto.** `listen` devuelve a veces un texto, a veces una tarea futura y a veces nada. `resume` usa `turn.done()` para cualquier valor verdadero. En conversación continuada, `"timeout"` entra por ahí. Con 10 s sin empezar a hablar, el bloque 313 reprodujo la excepción sin que existiera captura alguna. El bucle registra «Detector de voz no disponible», espera 3 s y vuelve a cargarlo. No se reinicia la unidad completa. Con una respuesta por invocación se evita esa excepción por cortocircuito, pero A01 sigue ocurriendo.

**Corrección propuesta.** Definir resultados distintos para espera agotada, aviso, cancelación, fallo y turno enviado. Solo el último contiene una tarea. Resolver el silencio normal volviendo a esperar el nombre dentro del mismo detector. Evitar el parche de ignorar cualquier excepción.

**Validación.** Dejar vencer las siete ventanas de seguimiento, probar silencio después de «Dime» y volver a invocar de inmediato. Cero excepciones, cero llamadas de pago, ningún cambio del proceso del detector por un vencimiento normal.

### A03 · Se declara reposo mientras hay una petición automática en curso

**P1 · Reproducido en Python y navegador · Confianza alta · Esfuerzo medio.**

**Ubicación.** C/input.py:26–40, 68–100, C/wake.py:81–89, 184–211, W/components/TalkControl.tsx:200–213, 246–254, D/verify.py:38–55 y D/deploy.py:89–99.

**Evidencia e impacto.** La captura automática queda en una variable local de `listen`. El controlador ve `idle` salvo durante `prompt`. El navegador mostró a la vez «Listo para hablar» y «Escuchando tu petición», con el botón habilitado. Un inicio manual de prueba liberó la toma automática. Un despliegue que comprueba solo `state == "idle"` también la consideraría libre. Se comprobó esa condición, sin desplegar durante una toma.

**Corrección propuesta.** Compartir un estado y un propietario de captura con identificador de turno. Distinguir espera del nombre, candidato, captura aceptada, cierre, procesamiento y reproducción. Mantener la prioridad manual durante la espera. Con una petición ya aceptada, exigir una cancelación inequívoca antes de sustituirla. Reservar el reposo al entrar en mantenimiento para evitar carreras.

**Validación.** Durante una petición simulada, el panel no se contradice, otra pestaña no descarta la toma y la comprobación previa al despliegue rechaza el estado ocupado. Al terminar vuelve a estar disponible sin reiniciar.

### A04 · Modificar la ventana de conversación o iniciar otra reproducción elimina la toma

**P1 · Reproducido con entradas simuladas · Confianza alta · Esfuerzo medio.**

**Ubicación.** C/wake.py:149–170, 204–222 y W/components/ConversationControl.tsx:115–145.

**Evidencia e impacto.** Se relee `follow_seconds` en cada bloque. Si cambia, se sale inmediatamente. `playing()` produce la misma salida. Cambiar de 10 a 15 segundos en el bloque 400, o simular que aparece sonido en ese momento, causó una limpieza y cero entregas. La pausa dentro de la frase sí se congela al inicio. Apagar la escucha expresamente es un descarte previsto y debe conservarse.

**Corrección propuesta.** Fijar la ventana al iniciar el turno y aplicar el nuevo valor al rearmar. Coordinar reproducción y captura antes de iniciar otro emisor. Si empieza audio externo, no inyectar el eco en el diálogo. Informar de interrupción y distinguirla de una cancelación solicitada.

**Validación.** Cambiar duración, selección de seguimiento, prueba de altavoces y reproductor en mitad de captura. Verificar por separado el apagado explícito. Nunca terminar con pérdida silenciosa.

### A05 · Ruido breve o texto filtrado pueden cerrar la conversación como si el usuario se hubiera ido

**P1 · Reproducido por componentes · Confianza alta · Esfuerzo medio.**

**Ubicación.** C/detector.py:110–128, C/wake.py:130–146, 195–211, E/audio.py:71–85 y C/service.py:39–59.

**Evidencia e impacto.** Un solo bloque marcado como voz durante el seguimiento inicia la toma y deja de contar el plazo de espera. Con 5 s de pausa y un pulso de 32 ms en la simulación se entregó un turno. Si el nivel resulta insuficiente, queda texto vacío o se filtra la salida, el trabajador devuelve `None` y no se reanuda la conversación. La expresión regular de descarte también elimina una frase como `[ruido] Gracias. (voces)` porque solo comprueba los extremos. Cuando queda únicamente el nombre tras normalizar, tampoco hay respuesta por esa ruta.

**Corrección propuesta.** Distinguir candidato breve, voz confirmada, anotación de ruido, voz incomprensible y despedida. Limpiar anotaciones individuales sin perder las palabras intermedias. Reabrir la ventana por el tiempo restante si el candidato era ruido, sin crear un bucle infinito ni hablar por cada ruido. Dar una señal discreta si sí hubo una petición clara que no pudo transcribirse.

**Validación.** Un impulso, silencio, frase débil, frase entre anotaciones, nombre aislado y despedida. Si tras un ruido llega una pregunta válida dentro del plazo debe aceptarse una sola vez.

### A06 · Una lectura parcial se equipara a una desconexión del micrófono

**P2 · Inspección · Confianza alta en la ruta, frecuencia desconocida · Esfuerzo bajo.**

**Ubicación.** C/wake.py:158–180, 214–222.

**Evidencia e impacto.** La tubería sin búfer hace un único `read(1024)`. Un bloque corto provoca `Audio interrumpido` y limpieza aunque pudieran llegar los bytes restantes. El descriptor listo indica datos disponibles, sin garantizar un bloque completo. No consta que ocurriera en los relatos.

**Corrección propuesta.** Reunir exactamente 1.024 bytes por trama, distinguir fin de flujo y cancelación y limitar la ausencia de progreso. Verificar de nuevo el propietario antes de procesar el bloque.

**Validación.** Inyectar 512+512, 1+1.023, EOF a mitad, retirada del dispositivo y cancelación durante una lectura. Las tramas completas deben llegar sin saltos ni duplicaciones.

<a id="audio"></a>
## Prueba de resistencia del reconocimiento

Para aislar el detector de la transcripción se entregó PCM mono de 16 kHz y 16 bits **directamente a las clases de captura instaladas**, sin pasar por el cierre de A01. El audio se sintetizó con CarlFM en temporales privados, sin reproducirlo. Se utilizó un proceso aparte con prioridad reducida, cuatro hilos y entrada acelerada. Durante algunas pruebas hubo otras comprobaciones ligeras. Los tiempos incluyen la alimentación acelerada y el arranque en frío cuando corresponde. **No son una estimación de la latencia después de hablar ni una clasificación de precisión.**

La prueba de estrés intercalaba una frase repetida doce veces entre marcadores de inicio, centro y final. Se buscaron literalmente «Granada», «biblioteca», «Barcelona» y «montaña», ignorando mayúsculas y tildes. Las dos generaciones de CarlFM duraron distinto. Los cuatro últimos motores de la tabla compartieron el mismo PCM. No se puede comparar la precisión de Faster con esos cuatro usando estas pasadas.

| Motor | Audio | Resultado observado | Marcadores en el orden indicado |
| --- | ---: | --- | --- |
| Faster Whisper INT8 | 85,528 s | Venció la lectura del socket a los 120 s. El trabajador se cerró sin texto. | Sin resultado |
| Surus | 82,952 s | 207 palabras, 17,46 s de ensayo | 1 / 1 / 1 / 12 |
| Whisper Base Q8 | 82,952 s | 147 palabras, 13,89 s | 0 / 1 / 1 / 8 |
| HiTZ Q8 | 82,952 s | 84 palabras, 13,35 s. Cola repetitiva en la salida. | 1 / 0 / 1 / 4 |
| Whisper Base | 82,952 s | 147 palabras, 28,80 s | 0 / 1 / 1 / 8 |

**Control con un relato distinto.** Se repitió Faster Whisper con 15 frases variadas, 189 palabras de referencia y 74,296 s. Terminó en 24,70 s de ensayo, devolvió 189 palabras y conservó los otros tres marcadores. El marcador literal inicial no coincidió. Contar palabras no mide exactitud. La prueba muestra que el vencimiento anterior no es un corte fijo a los 74 u 85 segundos de habla.

Un marcador ausente puede deberse a sustitución fonética, omisión del modelo o segmentación. No prueba que se perdiera PCM. El texto muy repetitivo y la cadencia acelerada fuerzan un caso difícil. Hace falta una prueba a velocidad real con discurso natural y consentimiento para cualquier grabación. Ninguna de estas medidas atribuye los dos relatos perdidos al modelo elegido.

<a id="reconocimiento"></a>
## B · Reconocimiento, recursos y recuperación

### B01 · Faster Whisper puede agotar el tiempo de respuesta aun después de salvar la captura

**P1 · Reproducido con el modelo instalado · Confianza alta · Esfuerzo alto.**

**Ubicación.** E/inference.py:29–61, E/recognition.py:45–59, 93–140, C/service.py:39–49, 95–96.

**Evidencia e impacto.** El proceso recibe trozos durante el habla, pero la rama Faster los acumula como vectores en coma flotante. Solo los concatena y transcribe al recibir el terminador. La lectura del resultado tiene un plazo de 120 s sin señal de progreso. En la prueba repetitiva se produjo `TimeoutError` en `response.readline()` y después `RuntimeError` en `transcript()`. Se mata el proceso. No se escribe ninguna pregunta recuperable.

Además del audio PCM y WAV, diez minutos a 16 kHz requieren unos 38,4 MB de muestras en float32 y otro tanto durante la concatenación, antes de contar modelo, características y otros objetos. Es una estimación aritmética, no una medición de memoria pico.

**Corrección propuesta.** Dar a Faster un procesador de bloques acotados con identificador de captura, posición y progreso real. Tratar un bloqueo como tal y preservar provisionalmente el material de una petición aceptada según B03. Limitar recursos por bloque y controlar la cola pendiente. Aumentar el plazo sin medir progreso solo alargaría el silencio ante un proceso atascado.

**Validación.** Repetir ambos relatos, probar discurso con pausas y continuo, ralentizar el hijo y simular que deja de responder. Verificar una sola entrega completa o un estado recuperable identificable, memoria acotada y siguiente turno operativo.

### B02 · El procesamiento anticipado de Whisper puede abandonarse para todo el resto del relato

**P1 · Reproducido · Confianza alta · Esfuerzo alto.**

**Ubicación.** C/progressive.py:18–46, 63–112, 118–134 y E/audio.py:88–98.

**Evidencia e impacto.** Tras 25 s sin un corte aceptable, `process_blocks` devuelve el control definitivamente. Se verificó con 26 s de señal de amplitud 264, seguidos de 2 s de silencio. El hilo ya había terminado, con desplazamiento cero y `failed=False`. El silencio nuevo no se consideró y se invocó la pasada completa. Además, un bloque dudoso, una excepción o determinados prefijos pueden obligar a transcribir de nuevo todo el archivo. El reconocimiento por CLI tiene un plazo fijo de 240 s por llamada.

El corte natural exige 600 ms con todos los picos por debajo de 240 en las tramas pertinentes. Una habitación con ruido puede no cumplirlo. Los 25 s **no eliminan automáticamente el audio**. Trasladan el trabajo al cierre y pueden hacer que se pierda el beneficio del procesamiento anticipado.

**Corrección propuesta.** Seguir explorando la grabación. Si no aparece una pausa segura, usar ventanas acotadas con solape y reconciliación por tiempo, conservar la frontera ya confirmada y revisar solo la zona dudosa. Separar dictado de comandos de memoria. Una petición larga que empieza por «recuerda» no debe forzar por sí sola el reprocesamiento de veinte minutos.

**Validación.** Señal continua de 26 s seguida de una pausa, ruido persistente, pausa a ambos lados de 25 s, palabra partida y fallo de un bloque intermedio. Comparar rangos PCM consumidos, marcadores, duplicaciones y espera al cierre en los tres modelos de whisper.cpp.

### B03 · Un fallo anterior al diálogo deja al usuario sin un turno recuperable

**P1 · Reproducido en la ruta STT y verificado por inspección · Confianza alta · Esfuerzo alto.**

**Ubicación.** C/service.py:39–55, 95–96, 130–138, C/dialogue.py:69–85, 271–277, C/wake.py:202–222 y E/recognition.py:117–140.

**Evidencia e impacto.** Al fallar el reconocedor, el trabajador limpia el temporal en `finally`. El único aviso de fallo que recibe el panel es «No se pudo completar el turno». La petición se registra en la base de datos después de tener la transcripción. El sistema carece de una referencia que separe un error de captura, uno de STT y uno de generación antes de responder a «reintenta». El navegador no es imprescindible para hablar, por lo que un error exclusivamente visual puede pasar inadvertido.

**Corrección propuesta.** Asignar un identificador desde que se acepta la petición. Registrar etapas y resultado sin texto en el diario. Separar reanudar transcripción, reintentar generación y volver a reproducir. Mientras se decide la política de privacidad, preferir una recuperación efímera y limitada en memoria. Nunca conservar escucha ambiental, cancelaciones, pruebas silenciosas ni conversaciones en modo pez de forma persistente. Si se quiere recuperar después de reiniciar, hace falta una decisión expresa de conservación.

**Validación.** Forzar fallo de lectura, caída del STT, disco lleno, fallo de red y fallo de salida por separado. El reintento debe actuar sobre la etapa correcta o explicar que ya no hay material, nunca reenviar otra pregunta.

### B04 · Decir solo «Lux» provoca recargas innecesarias del STT residente

**P2 · Reproducido con proceso simulado y coherente con el diario · Confianza alta · Esfuerzo medio.**

**Ubicación.** C/wake.py:185–203, 217–222, E/recognition.py:61–69, 93–104, 133–135.

**Evidencia e impacto.** `detected` abre una captura real antes de distinguir nombre aislado de petición completa. Al obtener `prompt` se limpia esa captura. La cancelación de `ResidentCapture` llama a `engines.close()`, que mata el hijo. La prueba de cancelación de una captura residente llamó una vez a `kill` y dejó el motor sin nombre. El vigilante o la siguiente captura lo inicia otra vez. Hay selecciones repetidas del mismo modelo en el diario, sin que eso permita atribuir cada una a un motivo exacto.

**Corrección propuesta.** Mantener el candidato en un pequeño búfer hasta distinguir la petición o añadir al protocolo una operación para descartar solo el flujo actual. Exigir confirmación de reinicio de flujo y aislamiento de muestras entre turnos. Reservar la muerte del proceso para fallos, cambios de modelo o apagado.

**Validación.** Diez secuencias «Lux → Dime → pregunta» con Faster y Surus. Contar procesos y recargas, confirmar que no se transcribe el aviso, que la primera palabra sigue presente y que cancelar no contamina el turno siguiente.

<a id="memoria"></a>
## M · Diálogo y memoria del personaje

Todas las pruebas de escritura de esta sección usaron bases SQLite desechables y texto ficticio. Se distinguió el contenido de `turns`, los hechos confirmados de `memory` y el índice `search_turns`. El perfil personal tiene otro origen. «Olvidar» debe dejar claro en cuál de estas capas actúa.

### M01 · «Olvida» puede borrar un dato distinto por una sola palabra compartida

**P0 · Reproducido · Confianza alta · Esfuerzo medio.**

**Ubicación.** C/dialogue.py:92–100, 127–132, 259–268.

**Evidencia e impacto.** Tras «recuerda que mi color favorito es verde», se pidió «olvida mi deporte favorito». Lux confirmó la retirada del recuerdo y la memoria quedó vacía. `find` mezcla coincidencia exacta y búsqueda aproximada por tema o valor. Si queda un único candidato se borra sin comprobar identidad. También se marcan turnos como no utilizables. El texto histórico no se destruye necesariamente, pero la referencia activa sí se pierde.

**Corrección propuesta.** Separar búsqueda informativa de resolución para escritura. Permitir eliminación directa únicamente con identificador inequívoco o tema normalizado exacto. Si hay candidatos aproximados, pedir confirmación vinculada al registro concreto y con caducidad. Proteger frente a confirmaciones tardías tras cambiar el recuerdo.

**Validación.** Tema inexistente que comparte una palabra, coincidencia solo con el valor, alias inequívoco, dos registros parecidos, cancelación y confirmación después de una edición. Verificar el contenido de las tres capas y que no cambió nada al pedir aclaración.

### M02 · El analizador convierte conversación normal y rectificaciones en escrituras

**P1 · Reproducido · Confianza alta · Esfuerzo medio.**

**Ubicación.** C/dialogue.py:214–254, C/progressive.py:126–134.

**Evidencia e impacto.** «Cambia de tema a música» produjo un recuerdo de tema «de tema» y valor «música». «Recuerda que mi lema es tranquilo, espera, no» guardó el valor con la retractación incluida. La expresión `cambia … a …` crea registros aunque no haya dato previo. Volver a transcribir el audio entero no resuelve la interpretación de la intención.

**Corrección propuesta.** Limitar las correcciones a temas conocidos y distinguir cambiar de asunto de corregir la memoria. Antes de escribir, detectar retractaciones y peticiones ambiguas o largas. Preguntar por el valor final si procede. Conservar los comandos locales claros sin exigir una confirmación indiscriminada para cada frase.

**Validación.** Cambiar de tema, cambio de preferencia real, relato que cita un comando, duda al final y orden explícita. Los casos conversacionales deben llegar al diálogo sin efectos persistentes. Una escritura aceptada debe ser atómica con su registro de origen.

### M03 · Olvidar o corregir puede dejar el dato en contexto y ocultar mensajes ajenos

**P1 · Reproducido · Confianza alta · Esfuerzo alto.**

**Ubicación.** C/dialogue.py:102–132, 134–155, 282–291.

**Evidencia e impacto.** La exclusión busca el valor como subcadena y todas las palabras del tema en el mismo turno. Tras olvidar un registro ficticio de ciudad, una respuesta previa «Vives en Quito» siguió en el historial remitido porque no contenía el tema. En sentido contrario, retirar «mi color = azul» excluyó un turno sobre «azulino» que también contenía «color». Se pierde contexto útil y una afirmación supuestamente retirada puede reaparecer.

**Corrección propuesta.** Mantener procedencia y versión de hechos usados en cada turno. Invalidar esas referencias y comprobar tanto contexto reciente como histórico antes de construir la solicitud. Para datos antiguos sin procedencia, proponer una revisión conservadora. Diferenciar retirar de conversación, borrar historial y editar el perfil. No purgar históricos ni copias privadas automáticamente.

**Validación.** Tras olvidar o corregir, inspeccionar con datos de prueba las instrucciones y mensajes que saldrían hacia el modelo, antes y después de reiniciar y cambiar de hilo. Cubrir paráfrasis, subcadenas y turnos con varios asuntos. Mantener el resto de la historia disponible.

### M04 · «Reintenta» puede responder una pregunta de otro día y alterar el orden del hilo

**P1 · Reproducido y con condición presente en la Pi · Confianza alta · Esfuerzo medio.**

**Ubicación.** C/dialogue.py:69–90, 237–238, 271–304, C/service.py:67–75.

**Evidencia e impacto.** `pending()` busca la última fila sin respuesta del hilo, sin verificar si sigue siendo el fallo vigente. En la Pi había dos pendientes utilizables del hilo actual, del 7 y del 18 de diciembre, anteriores a los relatos. No se ejecutó «reintenta» contra esos datos. En una base aislada, tras fallar A, contestar B y reintentar, el modelo recibió B antes de A, pero las filas futuras quedaron ordenadas como A antes de B al completar el identificador viejo.

**Corrección propuesta.** Vincular el reintento inmediato al último resultado fallido de esa sesión y etapa. Un turno satisfactorio posterior lo desactiva o exige selección explícita. Para rescatar peticiones anteriores, crear un nuevo intento con enlace al original y conservar un orden cronológico de entrega. No borrar los pendientes existentes.

**Validación.** Fallar A, completar B, reintentar. Repetir tras reinicio, cambio de hilo, error STT sin fila y doble pulsación. Verificar que la identidad del intento y el orden observado coinciden y que no se duplica el coste por reenvío accidental.

### M05 · La ausencia de clave desvía silenciosamente la memoria al entorno de pruebas

**P1 · Reproducido en entorno aislado · Confianza alta · Esfuerzo medio.**

**Ubicación.** C/dialogue.py:197–220, 247–268, 292–303.

**Evidencia e impacto.** La existencia de una clave no vacía elige entre `real` y `demo`. Sin clave, un «recuerda» normal se confirmó con éxito, dejando cero registros en la base real y uno en la de pruebas. Al reponer la clave cambia también la base consultada. Una clave caducada pero no vacía sigue otra ruta. No se observó pérdida de clave durante las historias.

**Corrección propuesta.** Hacer explícito el modo de simulación. Decidir la base por el entorno, y la disponibilidad de generación por la credencial. Si se admiten comandos locales sin API, indicar que se trabaja sin conexión y preservar el destino correcto. Nunca fusionar las bases de forma automática.

**Validación.** Clave ausente, vacía, rechazada, repuesta y simulación explícita. Verificar que los comandos operativos no se escriben en la base de pruebas y que ningún ensayo modifica el personaje.

### M06 · El modo pez ofrece reintentar sin mantener una petición reintentable

**P2 · Reproducido · Confianza alta · Esfuerzo bajo.**

**Ubicación.** C/dialogue.py:222–239, 271–281, 291–304 y C/service.py:67–75, 82–84.

**Evidencia e impacto.** En modo pez, después de fallar una solicitud simulada, el texto enviado al segundo intento fue literalmente «reintenta». La resolución de pendientes solo se ejecuta fuera de ese modo. Sin embargo, la locución de error es común.

**Corrección propuesta.** Mantener en RAM un único intento efímero en modo pez o pedir que se repita la frase. Vaciarlo al salir, reiniciar o cambiar de hilo. No consultar SQLite para suplirlo.

**Validación.** Fallo, reintento en modo pez, salida y nueva sesión. Ninguna fila, perfil ni recuerdo real debe intervenir en esa recuperación.

### M07 · El contexto de relatos largos crece sin presupuesto y busca por orden alfabético

**P2 · Reproducido en selección, impacto de coste por inspección · Confianza alta · Esfuerzo medio.**

**Ubicación.** C/dialogue.py:14–36, 87–100, 134–155, 282–295.

**Evidencia e impacto.** Se envían íntegros hasta ocho pares recientes, además del mensaje actual, hechos y extractos. No hay un presupuesto de entrada según modelo. `match_context` elige los primeros doce términos distintos en orden alfabético. En una consulta sintética, una palabra clave al final del alfabeto quedó fuera. Un mismo turno antiguo puede aparecer en el resumen y en la recuperación. El límite de salida de 720 tokens no limita ese volumen de entrada. No se midió factura ni un rechazo del proveedor.

**Corrección propuesta.** Reservar primero espacio al mensaje actual y a la identidad, deduplicar por identificador y seleccionar términos según relevancia. Presupuestar contexto secundario y resumirlo de forma trazable. Si el relato actual no cabe, acordar cómo procesarlo sin truncarlo ni disparar peticiones adicionales sin control.

**Validación.** Ocho relatos largos, pregunta breve con término relevante al final del alfabeto, cambio de tema y recuerdo corregido. Medir volumen de entrada antes de la red, confirmar que se conservan los hechos actuales y contar llamadas.

<a id="respuesta"></a>
## R · Generación, síntesis y reproducción

### R01 · El reintento de respuestas largas queda inhibido al encolar la primera frase

**P1 · Reproducido con flujo de eventos simulado · Confianza alta · Esfuerzo medio.**

**Ubicación.** C/dialogue.py:158–194, C/streaming.py:95–101,121–135,153–174, C/service.py:60–75, C/wake.py:130–146.

**Evidencia e impacto.** El primer presupuesto de salida es de 720 tokens. La segunda petición de 1.200 solo se intenta si la causa es `max_output_tokens` y `speech.started` sigue a falso. Ese indicador cambia al poner texto en la cola, antes de generar audio. La diferencia se reprodujo con dos flujos controlados.

| Flujo recibido | Presupuestos solicitados | Resultado |
| --- | --- | --- |
| Texto todavía sin frase encolada y respuesta incompleta por longitud | 720 y 1.200 | Una respuesta final correcta en el control |
| «Primera frase. Y luego» y la misma interrupción | Solo 720 | Primera frase y aviso de corte, turno pendiente |

En el segundo caso, el trabajador devuelve `None` justo después de encolar «Se ha cortado la respuesta. Puedes decir reintenta». El modo conversación exige un resultado `True` para escuchar la continuación. Decir «reintenta» directamente tras el aviso puede no servir sin volver a invocar a Lux. Tampoco se sabe si la persona llegó a oír la primera frase. Este presupuesto restringe lo que **contesta** Lux y es independiente de A01.

**Corrección propuesta.** Registrar cuánta salida se ha generado, sintetizado y entregado al proceso de reproducción. Permitir el segundo intento acotado solo cuando se pueda cancelar con certeza la salida anterior sin duplicarla. Si ya hubo entrega, marcar respuesta parcial, conservar el punto de continuación y ofrecer una acción que realmente esté disponible en el modo elegido. Evitar regenerar por sorpresa una respuesta ya pronunciada o abrir una sucesión de llamadas de pago.

**Validación.** Interrumpir antes del primer punto, después de encolar, tras escribir PCM y a mitad de un relato. Comprobar número de peticiones, orden, ausencia de prefijos repetidos, estado guardado y que se pueda actuar siguiendo literalmente el aviso.

### R02 · La memoria da la respuesta por terminada aunque no haya salido audio

**P1 · Reproducido con fallo de síntesis · Confianza alta · Esfuerzo medio.**

**Ubicación.** C/dialogue.py:74–80,292–304, C/service.py:60–75, C/streaming.py:121–137,153–187.

**Evidencia e impacto.** Con una respuesta válida y un sintetizador que lanza una excepción, la base de prueba ya contenía el par «prueba» / «Esto se pierde.». Había cero entregas de PCM, ninguna petición pendiente y el trabajador terminaba con `RuntimeError`. `Dialogue.reply` guarda el resultado antes de que `Speech.__exit__` espere a los trabajos de voz. La conversación posterior puede dar por conocida una explicación que nunca se reprodujo. Pedir «reintenta» podría recuperar otra pregunta, como en M04.

**Corrección propuesta.** Guardar el texto generado, el estado de su entrega y el identificador de turno por separado. Marcar los fallos de síntesis, reproducción parcial y finalización del reproductor. Permitir repetir localmente la última respuesta fallida sin consultar de nuevo al modelo. El éxito de PipeWire acredita la entrega al sistema de audio. No demuestra el sonido físico de un amplificador apagado.

**Validación.** Inyectar error de sintetizador, tubería rota, proceso de salida que termina con error y cancelación tras varias frases. Reiniciar en una base desechable y comprobar recuperación sin doble escritura, generación adicional ni suposición de que se oyó todo.

### R03 · Una discrepancia entre texto progresivo y final puede ocultar el resto de la respuesta

**P2 · Reproducido con eventos divergentes inducidos · Confianza alta en la ruta, incidencia real desconocida · Esfuerzo medio.**

**Ubicación.** C/streaming.py:30–47,86–111.

**Evidencia e impacto.** Se inyectó el fragmento «De acuerdo. » y se cerró con el texto final «De acuerdo, está bien. Aquí tienes el resto.». La comparación del prefijo por palabras falló por la puntuación. La rama de discrepancia registró el aviso y encoló solo el contenido pendiente del búfer, en ese punto vacío. Salió «De acuerdo.» y se guardó la respuesta completa. No se ha observado esta divergencia en una respuesta real del proveedor.

**Corrección propuesta.** Comparar lo entregado con el texto definitivo teniendo en cuenta espacios y puntuación inocuos. Si la continuación es inequívoca, enviar el sufijo que falta. Si cambió el sentido, registrar entrega parcial y habilitar repetición explícita. Evitar que una discrepancia se contabilice como éxito total.

**Validación.** Probar cambio de puntuación, cambio sustancial de palabras, espacios, varias partes, rechazo, texto final adicional y cierre idéntico. Comparar lista de frases entregadas y estado de memoria.

### R04 · Desactivar conversación puede dejar trabajos bloqueados más allá del plazo de parada

**P2 · Inspección · Confianza alta en el conflicto de plazos · Esfuerzo medio.**

**Ubicación.** C/dialogue.py:158–170, C/streaming.py:19–47,121–124,177–187, C/resident.py:51–84, C/service.py:60–75,175–195, C/input.py:137–149, D/lux-voice.service:14–18.

**Evidencia e impacto.** La petición abre la red con un plazo de 30 s por operación. La lectura de eventos carece de una comprobación de parada y de un plazo total. Un flujo muy lento podría seguir produciendo eventos. La salida espera a los hilos y el proceso residente también admite esperas superiores a los 15 s de `TimeoutStopSec`. Al desactivar o cambiar de modo, el supervisor podría tener que matar el proceso antes de cerrar ordenadamente el turno. No se forzó una parada en la Pi.

**Corrección propuesta.** Propagar la cancelación al transporte, a la síntesis y a las colas. Interrumpir lecturas bloqueadas, fijar un plazo total para terminar trabajos dentro del margen del servicio y dejar estado recuperable si la operación no terminó. Distinguir cancelación del usuario de error de red y evitar locuciones tardías al reactivar.

**Validación.** Red sin cabeceras, eventos que gotean, síntesis colgada y reproductor lento en un servicio aislado. Solicitar parada en cada fase y comprobar duración inferior al plazo, ausencia de hijos, cierre de audio y estado de la base tras nuevo inicio.

<a id="panel"></a>
## W · Panel y control del servicio

En las comprobaciones del navegador se utilizó la interfaz servida por la Pi con respuestas controladas en un contexto aislado de Playwright. Las acciones de control se interceptaron. Ningún clic de la prueba abrió el micrófono real o una sesión facturable. El contraste con el receptor Python permite separar el fallo de pantalla de lo que podría ocurrir en el dispositivo.

### W01 · Un botón del modo clásico puede iniciar una sesión Live si la vista está desactualizada

**P1 · Reproducido en interfaz con cambio de modo simulado y comprobación del receptor · Confianza alta · Esfuerzo medio.**

**Ubicación.** W/components/TalkControl.tsx:25–37,115–145,158–169,205–226, W/pages/api/conversation.ts:12–22,48–63, C/input.py:68–90, C/live.py:145–155,211–221.

**Evidencia e impacto.** Con el panel aún en clásico se pulsó «Grabar sin mantener» y se simuló que el receptor ya estaba en Live. La orden contenía `action` y `client`. Faltaba identificar el modo en el que se había pulsado. El receptor real deriva la acción al controlador que esté ejecutándose. Al devolver `live` con sesión propia en escucha, la pantalla pasó a «Sesión abierta» y emitió tres renovaciones `keep` en la observación, sin pedir otra confirmación. Un cambio desde otra pestaña entre consulta y pulsación podría abrir audio bidireccional de pago donde se esperaba grabar un turno local. No se envió audio real para reproducirlo.

**Corrección propuesta.** Asociar el inicio a modo esperado y generación del servicio. Comprobar ambos dentro de la misma sección crítica que reserva el micrófono. Si cambian, rechazar la orden, actualizar el panel y exigir una pulsación nueva. Asociar renovaciones y cierre a la sesión iniciada, sin convertir un gesto de clásico en una activación de Live.

**Validación.** Dos pestañas, ambos sentidos de cambio y reinicio entre consulta e inicio. En cada conflicto debe haber cero aperturas de dispositivo, cero conexiones al proveedor y un mensaje concreto en la pestaña desactualizada. Un cierre de una sesión anterior no debe afectar a la nueva.

### W02 · Perder la confirmación de inicio deja una grabación sin controles y puede perder el turno

**P1 · Reproducido en interfaz y simulación de caducidad en Python · Confianza alta · Esfuerzo medio.**

**Ubicación.** W/components/TalkControl.tsx:115–147,158–198,205–218,265–278, C/input.py:10,26–41,68–90.

**Evidencia e impacto.** Se simuló que el servidor aceptaba el inicio con bloqueo y la respuesta se perdía. La web llamó a `clearClassic`. La consulta siguiente mostró «Grabando» y el error de red, pero faltaban Enviar y Cancelar. Solo se había enviado el inicio, sin renovaciones. El servidor caduca la propiedad al cabo de 8 s y desconecta. En otro ensayo perder `owned` tras una renovación devolvió el panel a disponible sin explicar la pérdida de la toma. Es deseable cerrar el micrófono de un cliente desaparecido. Lo problemático es la falta de recuperación y de aviso al propietario que sigue presente.

**Corrección propuesta.** Identificar cada inicio de forma idempotente y reconciliar su estado al reconectar. Si se confirma que sigue siendo la misma grabación bloqueada, recuperar sus controles. Ante una pulsación ya soltada o identidad dudosa, cerrar de forma segura e informar del desenlace. Conservar una caducidad acotada y distinguir enviado, cancelado y caducado. Nunca enviar una toma solo por recuperar red.

**Validación.** Perder la respuesta antes y después de aceptar inicio, renovación, envío y cancelación. Probar reconexión a ambos lados de los 8 s, navegación con grabación bloqueada y pestaña cerrada. Comprobar que solo el propietario puede finalizar y que el panel informa si el turno se perdió.

### W03 · El modo guardado puede dejar de coincidir con el servicio y repetir la elección no lo corrige

**P1 · Reproducido con fallo simulado del supervisor · Confianza alta · Esfuerzo medio.**

**Ubicación.** luxos/pi5/main.py:30–56, W/server/conversation.ts:10–26, W/pages/api/settings/conversation.ts:26–46, W/components/ConversationControl.tsx:31–53.

**Evidencia e impacto.** Partiendo de clásico habilitado se pidió Live y se hizo fallar `systemctl` con `CalledProcessError`. La preferencia ya se había escrito. Al volver a pedir Live, el modo coincidente en disco evitó otro intento. Hubo una única llamada al supervisor entre ambas operaciones y la segunda comunicó habilitado en Live. La consulta añade el estado general `active` y no verifica qué controlador atiende el socket. Además, `try-restart` puede dejar parado un servicio que ya lo estaba. La interfaz puede anunciar un cambio que aún no se ha aplicado.

**Corrección propuesta.** Exponer por separado preferencia, estado del proceso, modo efectivo y último error de aplicación. Reconciliar contra el controlador, también si se repite el valor guardado. Para un servicio habilitado y caído, ofrecer recuperación explícita. Si el usuario lo dejó apagado, un cambio de modelo o modo debe respetarlo. Comprobar el modo antes de aceptar nuevos turnos, como en W01.

**Validación.** Simular error, tiempo agotado, arranque lento, servicio parado y servicio deshabilitado. Repetir la misma orden después de un error. Verificar que se puede recuperar sin elegir primero otro modo y que una preferencia de apagado sobrevive.

### W04 · Los selectores pueden quedarse atrás y el cambio de voz puede afectar al turno que ya empezó

**P2 · Reproducido en panel y comprobado por inspección · Confianza alta · Esfuerzo bajo a medio.**

**Ubicación.** W/components/TalkControl.tsx:54–85, W/components/ConversationControl.tsx:13–46, C/service.py:39–65,185–191, C/streaming.py:68–72.

**Evidencia e impacto.** Con el panel abierto, la fuente simulada de reconocimiento pasó de `fast` a `base`. Las consultas de conversación continuaron y solo hubo una lectura inicial del selector, que siguió mostrando Faster Whisper. Los ajustes se cargan al montar o al modificar en esa vista. Otra diferencia aparece si se cambia la voz durante una intervención. Se anuncia el próximo turno, pero la voz se lee al crear `Speech` después de transcribir. Puede cambiar la respuesta de la intervención actual.

**Corrección propuesta.** Revalidar ajustes al recuperar foco y cuando cambie la versión de configuración, respetando ediciones en curso. Fijar modelo y voz de cada turno al iniciarlo o, si se quiere permitir el cambio inmediato de voz, describir con precisión que afecta a la próxima síntesis. Mostrar el valor efectivo cuando difiera del guardado.

**Validación.** Dos clientes, regreso tras pausa del panel y cambio de voz durante captura, transcripción y reproducción. La pantalla debe converger al estado real y el audio debe seguir la regla anunciada sin mezclar voces dentro de una respuesta.

<a id="live"></a>
## L · GPT Live, opción Legacy

### L01 · Si muere la salida de audio, Live puede seguir enviando micrófono

**P1 · Reproducido con procesos y conexión simulados · Confianza alta · Esfuerzo medio.**

**Ubicación.** C/live.py:87–99,107–156.

**Evidencia e impacto.** `stream_audio` espera al emisor de micrófono y al lector de red. No espera a la terminación de `pw-cat` de salida. Con reproductor ya terminado en código 1, socket sin respuesta entrante y micrófono sintético activo, a los 100 ms seguía marcada la escucha, la tarea continuaba y el doble había contado 19 envíos. La cifra depende de la velocidad del doble. Demuestra que los envíos siguen siendo posibles hasta que llegue audio que falle al escribirse, se cierre la conexión o alguien cancele. El usuario puede creer que Lux ha dejado de responder cuando sigue abierta una sesión de red.

**Corrección propuesta.** Vigilar en paralelo la vida de ambos procesos, la entrada y la salida de red. Ante caída del reproductor, retirar el indicador, detener la captura, cancelar tareas y cerrar la sesión con plazo acotado y error visible. Conservar un cierre voluntario distinguible de un fallo.

**Validación.** Reproductor muerto antes del primer audio, a mitad de respuesta y mientras el servidor permanece en silencio. Verificar que dejan de salir tramas, que el micrófono queda libre y que se puede abrir una sesión nueva sin reiniciar Lux.

### L02 · Live puede anunciar el cierre de una sesión que nunca se abrió y conservar un fallo de arranque

**P2 · Reproducción parcial y revisión de inicialización · Confianza alta · Esfuerzo bajo a medio.**

**Ubicación.** C/live.py:101–104,145–179,224–240.

**Evidencia e impacto.** Forzando que `conversation` falle antes de anunciar activación, el bloque `finally` pidió el aviso de desactivación. Esta reproducción se interceptó. Además, el futuro que prepara los dos avisos se crea una sola vez. Si falla, cada `ready.result()` devuelve ese error aunque Piper se recupere. El reproductor de avisos también espera sin plazo propio. Un error transitorio puede inutilizar las siguientes aperturas o confundir al usuario sobre si ha hablado con Live.

**Corrección propuesta.** Registrar las transiciones conexión, aviso iniciado, escucha efectiva y cierre. Emitir el aviso de desactivación solo en un cierre coherente con la activación anterior. Indicar fallo de apertura por separado. Recrear los avisos si su preparación falló, con reintentos limitados y plazo para el reproductor.

**Validación.** Primera síntesis fallida y segunda correcta, rechazo de conexión, aviso bloqueado y cancelación antes o después de activar. Verificar la secuencia exacta de avisos, que no haya uno tardío y que el segundo intento no precise reiniciar el servicio.

<a id="recuperacion"></a>
## D · Recuperación, despliegue e identidad

### D01 · Una copia declarada completa puede pasar la verificación sin poder reconstruir la conversación

**P1 · Reproducido con archivo sintético · Confianza alta · Esfuerzo medio a alto.**

**Ubicación.** character/tools/snapshot_pi.py:39–63,88–109,111–161,183–185,208–217. Contrato del perfil en C/dialogue.py:205–210 y C/live.py:31–37.

**Evidencia e impacto.** Se creó un archivo temporal de formato 2, alcance `full`, con `snapshot.json` y las 13 entradas mínimas que exige la función. La única base era SQLite válida con una tabla ficticia `stub`. Los otros doce archivos estaban vacíos. `verify_snapshot` lo aceptó con `file_entries=13`. Faltaban tablas reales de conversación, el servicio operativo completo, voces utilizables, detector y variantes de reconocimiento. El hash exterior de una copia identifica cambios en sus bytes después de generarla. Por sí solo no detecta que se generó incompleta.

La generación normal intenta incluir directorios enteros y usa el mecanismo de copia de SQLite. La prueba demuestra **una carencia del verificador**. No prueba que falten datos de las copias existentes. También hay una discrepancia inversa. Clásico y Live admiten iniciar sin perfil privado, mientras que el generador y el verificador lo exigen. Una instalación sin ese fichero puede conversar y fallar al respaldarse.

| Metadatos de verificación locales consultados | Versión indicada | Entradas | SQLite verificadas |
| --- | --- | ---: | ---: |
| Estado · `20261219T113307.750719Z` | `20261219-113212-69a4f6aac86a` | 42 | 2 |
| Completa · `20261219T111223.016636Z` | `20261219-111017-24c5d81ead34` | 6.174 | 2 |

Son comprobaciones anteriores. La completa corresponde a una versión anterior a la de esta auditoría. No se creó una nueva copia ni se ensayó la restauración de esas conversaciones privadas.

**Corrección propuesta.** Definir el inventario exigible por versión y alcance. Verificar tipo, tamaño, hash, estructura mínima de la base y disponibilidad de dependencias para las opciones elegidas. Separar lo irremplazable de lo reinstalable con hash y procedimiento conocido. Registrar si el perfil estaba presente y detectar su desaparición si antes se esperaba. Probar restauración aislada con inicio sin red y datos de prueba. Mantener la última copia restaurable hasta verificar la siguiente.

**Validación.** Rechazar el archivo sintético, una voz vacía, SQLite íntegra sin esquema, un modelo truncado y una dependencia ausente. Aceptar una instalación legítima sin perfil según su manifiesto. Recuperar un turno sintético, una corrección de memoria y las preferencias con ambas clases de respaldo y sus dependencias documentadas.

### D02 · Que el STT figure disponible no acredita que el motor pueda transcribir

**P2 · Inspección, sin provocar fallos en los modelos reales · Confianza alta · Esfuerzo medio.**

**Ubicación.** D/stt_assets.py:10–44, D/stage.sh:26, D/verify.py:101–124,170–172, D/model-hashes.txt, W/pages/api/settings/stt.ts:8–19, E/recognition.py:45–69.

**Evidencia e impacto.** El instalador específico comprueba diez archivos por SHA-256 e importa las bibliotecas. El paquete de mantenimiento de la versión no incluye `stt.sha256` ni `stt.lock` y el inventario general de modelos no enumera `stt-v1`. La API ofrece cinco opciones según el acceso a sus rutas. El servicio marca el nombre como seleccionado al crear el proceso, antes de recibir señal de que ha cargado los pesos. Si el hijo termina inmediatamente, el monitor puede relanzarlo cada segundo. Una opción puede aparecer como disponible pese a fallar en el primer uso. Los cinco modelos sí procesaron audio en los ensayos de esta revisión.

**Corrección propuesta.** Llevar el inventario de STT a la verificación mantenida en cada versión. Separar instalado, cargando, listo y error. Exigir confirmación de carga con límite y una prueba breve de inferencia en el entorno de verificación. Ante fallos repetidos, espaciar reintentos, informar y respetar el modelo solicitado sin sustituirlo a escondidas. Evitar mantener todos los motores en RAM para verificar su presencia.

**Validación.** En instalación desechable, dejar un fichero accesible pero truncado, suprimir una biblioteca o provocar la salida del trabajador antes de estar listo. Verificar diagnóstico, recuperación al corregir la causa y que no se acumulen procesos ni se cambie la preferencia del usuario.

### D03 · Las instrucciones de Lux describen una etapa anterior del propio robot

**P2 · Contraste de fuentes · Confianza alta · Esfuerzo bajo.**

**Ubicación.** C/hardware.txt:1, C/live_identity.txt:5, C/dialogue.py:205–211,283–290, [historial de tracción](../hardware/drivetrain.md) en las líneas 481, 503 y 519 de la revisión.

**Evidencia e impacto.** Los dos modos presentan la tracción física como pendiente. Ya hay ensayos en suelo documentados, aunque quedan validaciones del montaje. Clásico describe la transcripción local únicamente mediante Whisper y permite seleccionar también Surus. Que el robot haya rodado no acredita que esté conectado en ese instante ni que el diálogo pueda controlar las ruedas. El texto fijo puede generar explicaciones contradictorias sobre quién es Lux y qué tiene disponible.

**Corrección propuesta.** Mantener separados la identidad estable aprobada, los hitos ya alcanzados, el equipo actualmente conectado y las acciones que la conversación tiene permiso y capacidad de ejecutar. Aportar solo información comprobable y coherente con la modalidad actual. Preservar el carácter, el perfil privado y el alcance de las herramientas. Sincronizar las fuentes del personaje cuando se autorice el cambio.

**Validación.** Inspeccionar las instrucciones preparadas para ambos modos, con y sin plataforma conectada, y con Whisper o Surus. Deben reconocer las pruebas ya realizadas sin inventar lectura de sensores o capacidad de conducir desde una conversación.

<a id="plan"></a>
## Orden propuesto para corregir, pendiente de autorización

La tabla sirve para autorizar bloques separados. La prioridad indica gravedad. El orden de abajo tiene en cuenta las dependencias y las pruebas necesarias para cambiar el sistema con garantías. El diagnóstico no requiere cambiar de voz, reducir el modelo ni acortar la pausa que eligió el usuario.

| Bloque | Trabajo que se podría autorizar | Condición para pasar al siguiente |
| --- | --- | --- |
| 0 · Reproducción y protección | Convertir los casos mínimos de A01, A02, M01, M02 y D01 en pruebas. Verificar copia externa y ensayo de restauración antes de cualquier migración. No tocar recuerdos históricos. | Los casos fallan por la causa descrita en la revisión auditada y la comprobación de recuperación distingue una copia completa de una incompleta. |
| 1 · Protección inmediata de memoria | M01 y M02. Separar lectura aproximada de escrituras, confirmación y eliminación. | Un dato ajeno nunca se modifica por similitud o por una charla ordinaria. |
| 2 · Escucha y propiedad del turno | A01–A06, B01–B04. Separar plazos, hacer explícitos los resultados del detector, acotar los bloques, medir progreso y recuperar fallos. Integrar la parte de W02 relativa a propiedad. | Un relato largo llega una sola vez, los silencios son normales y cancelar detiene la toma. Se comprueba cada modelo sin cambiar la preferencia del usuario. |
| 3 · Reintento, memoria y voz | B03, M03–M07, R01–R04. Enlazar cada intento con su fase y registrar qué parte de la respuesta salió. | Fallos de STT, generación, síntesis y reproducción se recuperan por la etapa adecuada, con contexto y orden correctos. |
| 4 · Controles y modos | W01–W04 y L01–L02. Exigir modo efectivo y sesión, supervisar ambos extremos de audio y reconciliar la interfaz. | Un control viejo nunca abre Live. La pérdida de red o del altavoz no mantiene un micrófono huérfano. El apagado voluntario se respeta. |
| 5 · Operación y coherencia | Completar D01–D03, añadir comprobación de disponibilidad al despliegue y actualizar la descripción técnica del robot. | Restauración aislada, inferencia breve, controles y preferencias comprobados desde una instalación limpia. |

**Unidad de seguimiento propuesta.** Un solo identificador por intervención desde la aceptación de voz. Distintos intentos pueden compartir ese identificador. Los fragmentos internos de STT no son mensajes del usuario. Una respuesta ya generada puede requerir solo reproducción. Registrar por etapa duración, motivo de cierre, cantidad de audio procesado, modelo efectivo y número de intentos. Evitar frases, muestras, claves, perfil e instrucciones privadas en el diario. Separar en las mediciones el silencio elegido por la persona del tiempo de cómputo.

**Despliegue posterior a la autorización.** Trabajar en las fuentes de Windows, mantener el espejo de `character/source/`, conservar preferencias y usar el despliegue versionado habitual. Si hay evolución de SQLite, probarla en copias desechables y preparar reversión de datos por separado. Una reversión del programa nunca debe sustituir la memoria por una copia antigua. Verificar que no hay una captura en curso antes de cambiar de versión. Las primeras comprobaciones deben ser silenciosas y con red simulada. Cualquier ensayo con sonido real requiere aviso previo.

<a id="aceptacion"></a>
## Criterios de aceptación para la siguiente intervención

Esta matriz describe las pruebas **pendientes tras una corrección**. No representa ensayos ya superados. Cada familia debe guardar el resultado observado y la versión probada sin incorporar conversaciones privadas al repositorio.

| Familia | Preparación y estímulo | Criterio observable |
| --- | --- | --- |
| Límite del minuto | Repetir las dos fronteras exactas de A01 y después 59,9 / 60 / 60,1 s de voz con seguimiento y con «Lux» unido a la petición. | Una sola entrega tras silencio real. Cero cierres por edad o envíos parciales al diálogo. |
| Relato sostenido | 2, 5, 10 y 20 min con frases variadas y marcadores por minuto. Repetir el caso continuo y el de frases repetidas. Comparar en velocidad real y alimentando el detector por bloques. | Secuencia de muestras sin huecos ni duplicados. Registrar por separado errores lingüísticos del STT. Una respuesta por relato. Memoria y cola acotadas, sin crecimiento residual entre turnos. |
| Pausas | Ajustes de 1, 2, 3, 4 y 5 s. Inyectar un silencio un bloque por debajo y otro justo en el umbral redondeado a 32 ms. | El primero no envía y el segundo cierra una sola vez. La decisión tomada al empezar no cambia a mitad de frase. |
| Sesión oral | Una respuesta, conversación, nombre aislado, petición unida al nombre, despedida, ruido, silencio y nueva invocación. Probar las siete ventanas positivas. | Un «Dime» local cuando corresponda. Sin consultas por mero silencio. Rearme sin excepción, eco, bucle de avisos o necesidad de repetir el nombre tras cada turno de conversación. |
| Modelos | Base, Base Q8, HiTZ Q8, Faster y Surus. Alternar arranque en frío, motor listo, cancelación de candidato y error de proceso. | El selector coincide con el proceso que trabajó. Diagnóstico de fallo específico y recuperación del turno permitido. Cero sustituciones ocultas. |
| Memoria | Copias artificiales con hechos similares, dos hilos, pendientes antiguos, correcciones, rectificaciones y modo pez. | Comprobar filas, índice y petición final simulada. Ni modificación de temas ajenos ni reaparición de un dato retirado por las rutas acordadas. |
| Generación y audio | Eventos completos, incompletos, divergentes o lentos. Fallar antes del primer PCM, en medio y al final. | Número de peticiones conocido. Cero duplicados. El estado distingue texto guardado, audio parcialmente enviado y salida terminada. Recuperación local cuando ya hay texto completo. |
| Web | Mantener pulsado y grabar con bloqueo. Perder confirmaciones, pausar la vista, cambiar de pestaña, navegar y usar dos clientes a la vez. | No hay controles incompatibles con el estado. Se conserva la propiedad válida, se explica la caducidad y no se envía la toma sin la acción prevista. |
| Cambio de modo y Live | Fallar reinicio, cambiar desde otra pestaña, simular salida caída y detener durante apertura. | Ninguna sesión involuntaria. Sin envío de micrófono tras un fallo de salida detectado. Modo guardado y efectivo visibles. |
| Recuperación | Repetir D01, restaurar una copia de prueba en destino vacío y quitar deliberadamente una dependencia de STT. | La verificación rechaza el defecto y confirma una instalación válida sin escribir en la activa. |

### Cómo repetir las comprobaciones sin contaminar Lux

1. **Detector.** Usar `Segment.feed` con tramas de 1.024 bytes y probabilidades de voz predeterminadas. En seguimiento no hace falta reconocer el nombre. Para invocación directa, sustituir el decodificador por un resultado controlado. Conectar `Wake.listen` a un contador de entregas y a una captura desechable. Observar por separado evento del detector, entrega, limpieza y retorno de `resume`.
2. **STT.** Preparar audio sintético mono, PCM firmado de 16 bits a 16 kHz. Para la prueba de estrés intercalar los cuatro marcadores de la tabla entre las doce repeticiones, con pausas, y suministrar bloques de 32.000 bytes cada 25 ms. En el control variado, cada 100 ms. Conservar durante el ensayo el mismo PCM para todos los motores comparados. Para medir latencia real alimentar al ritmo de captura y separar último fonema, decisión de silencio, fin de STT, primer texto y primer PCM. Las frases generadas y los WAV de esta auditoría no se conservan. Se puede reproducir la condición, sin prometer cifras idénticas.
3. **Diálogo y salida.** Instanciar `Dialogue` con rutas de pruebas para datos y configuración. Sustituir red, síntesis y salida con dobles que registren llamadas en memoria. Inyectar respuestas por eventos y crear un reproductor ficticio que pueda fallar. En las pruebas de comandos comparar antes y después la memoria, los turnos, la búsqueda y el contenido destinado al modelo simulado.
4. **Web y Legacy.** Aislar el contexto de navegador e interceptar las órdenes antes de llegar al servicio. Cambiar solo el estado simulado del receptor. Para Live, usar micrófono, salida y socket simulados. Contar tramas tras fallos y comprobar que se cancelan las tareas.
5. **Recuperación.** Crear un archivo nuevo con la estructura mínima de D01 dentro de un directorio temporal. Usar `verify_snapshot` contra ese directorio. No restaurar nada sobre el personaje real.

### Qué se comprobó en esta revisión

| Fuente | Resultado y límite |
| --- | --- |
| Windows y Pi 5 | Revisión local `69a4f6a` y versión activa `20261219-113212-69a4f6aac86a`. Coincidieron 21 archivos Python y de texto cotejados con SHA-256 normalizando finales de línea en el código de la Pi. Esta comparación no certifica el resto del sistema operativo. |
| Estado del servicio | `lux-voice.service` activo al comprobar antes y después, PID 108066 y cero reinicios indicados por el supervisor. Modo clásico habilitado, activación por voz, conversación de 10 s, pausa de 5 s y Faster Whisper. Procesamiento progresivo, texto progresivo y voz por frases activos. Contexto adaptativo desactivado, cuatro hilos de reconocimiento. |
| Datos activos | Inspección en solo lectura. `quick_check` correcto, sin filas esperadas ausentes o sobrantes en la comparación del índice de búsqueda. Esto comprueba consistencia estructural, no la interpretación de las frases. |
| Pruebas existentes de Pi | 39 pruebas superadas y ninguna omitida en `tests/pi5/test_{latency,live,main,recognition,regressions,voice_input,wake}.py`. Ejecución aislada por entrada estándar en la Pi con los módulos disponibles, sin sustituir el servicio. |
| Pruebas web | 11 pruebas superadas con `node --test tests/web/dashboard.test.mjs`. Son verificaciones generales del panel. Los casos de control de conversación de esta ficha se probaron aparte con respuestas simuladas. |
| Espejo del personaje | `python character/tools/sync_sources.py --check` comprobó 60 archivos. No se regeneró ni se modificó el espejo. |
| Pruebas específicas | Reproducciones puntuales con dobles, SQLite temporal y audio local sintético. No se han añadido pruebas al código ni guardado los programas desechables. No se reprodujo sonido en los altavoces, no se envió audio del usuario ni se hicieron consultas de pago para probar estos casos. |

### Decisiones que conviene mantener abiertas

- **«Nueva conversación».** C/dialogue.py:134–155,230–235 abre otro hilo y sigue buscando en hilos anteriores. En una prueba, «telescopio azul» se recuperó desde el hilo previo. Puede ser coherente con la continuidad personal de Lux. Falta distinguir si se desea cambiar de tema conservando acceso histórico o aislar por completo un hilo. No se cuenta como defecto confirmado.
- **Recuperar audio tras un fallo.** Acordar si se permite retener brevemente el último turno aceptado, durante cuánto tiempo y con qué mecanismo de descarte. La auditoría no ha activado almacenamiento adicional.
- **Entender la voz real.** El audio sintético permite probar límites, gestión y errores. Queda por comprobar el habla espontánea del usuario, su acento, pausas, ambiente y el resultado acústico real con su equipo. Tampoco se validaron una sesión real de pago, una caída real del supervisor ni una migración física de disco.

**Punto de parada.** Auditoría y propuesta de pruebas. Ninguna corrección de esta lista está aplicada ni se ha reanudado la ampliación de motores TTS.

<a id="seguimiento"></a>
## Seguimiento de correcciones · 19 de diciembre

El informe anterior conserva el diagnóstico original. Esta sección distingue las pruebas posteriores de las condiciones que faltan por acreditar. Los ensayos no utilizan el micrófono real ni servicios de pago. Los cambios de datos son aditivos. Reversión de código por versión, sin restaurar SQLite sobre la memoria actual.

| Casos | Cambios y comprobación | Límites pendientes |
| --- | --- | --- |
| D01 | Copia externa de estado y completa verificadas. Rechazo de SQLite sin esquema, restauración de diálogo sintético en otro directorio, controles de presencia y huellas. | Sin reinstalación física desde cero. El perfil ausente se declara en copias nuevas. |
| M01–M02 | Temas exactos para correcciones y olvidos. Pruebas de valor compartido, cambio de tema, retractación, corrección y reinicio. | La comprensión de órdenes sigue siendo por patrones. |
| A01–A02 | Casos en los bloques 1.874 y 1.875, entradas de hasta 20 min simulados con las cinco pausas y ambas rutas. Espera sin voz en las siete ventanas. | Los 20 min son tramas simuladas. No se han transcrito veinte minutos de habla humana. |
| A03–A06 | Reserva de captura, ventana fijada durante la toma, aviso de reproducción concurrente, impulso aislado, anotaciones y lecturas parciales. | Falta una prueba física con música simultánea, desconexión de dispositivo y ruido ambiental. |
| B01–B04 | Bloques acotados, confirmación de progreso, reinicio de flujo y recuperación de fallo en RAM. Ensayo de 85,008 s con 14 repeticiones del marcador. Faster, Surus, Base y Q8 conservaron 14. HiTZ conservó 5 y, tras acortar la ventana con pausas, 14 en otra toma de 75,824 s. Se detuvo una variante anterior de Faster lenta. Se comprobó conservación de PID tras cancelar en ambos motores residentes. | El segundo PCM de HiTZ es distinto. El recuento no mide exactitud. Falta comparar habla espontánea continua y latencia real. Los temporales de trabajo crecen con el audio. |
| M03–M07 | Pruebas de contexto, subcadenas, memoria anterior, orden de reintento, credencial ausente, pez e historia larga. Se mantienen los hilos relacionados. | La exclusión de datos históricos sin procedencia es heurística. No garantiza retirar paráfrasis arbitrarias. Límite por caracteres del historial reciente, sin cortar el mensaje actual. |
| R01–R04 | Ensayos de respuesta incompleta, fallo de sintetizador, repetición sin red después de reiniciar, divergencia de puntuación y parada de un flujo bloqueado. | Se conserva el criterio de evitar una segunda llamada automática con texto ya encolado. Faltan apagados reales durante bloqueo de controladores y red. La salida de audio no certifica el estado físico del amplificador. |
| W01–W04 | Pruebas Python y navegador aislado. Inicio aceptado con respuesta perdida, recuperación de controles, caducidad anunciada, ajuste actualizado al recuperar foco y rechazo por cambio de generación. Fallo de supervisor y segundo intento simulado. | Sin desconexión física de la LAN ni dos usuarios reales. |
| L01–L02 | Proceso de salida caído con conexión silenciosa, apertura fallida y avisos coherentes mediante dobles. | No se abrió sesión de pago. |
| D02–D03 | Protocolo de arranque, fallo simulado de carga, prueba de pesos y descripción de la tracción en ambos modos. | Las instrucciones no conceden acceso al movimiento ni confirman hardware conectado. |

Pruebas reproducibles en [casos de conversación](../../tests/pi5/test_conversation_audit.py), [salida](../../tests/pi5/test_latency.py), [Live](../../tests/pi5/test_live.py) y [respaldo](../../tests/character/test_snapshot_audit.py). En Windows, incluir la raíz y luxos/pi5 en PYTHONPATH. El procedimiento de despliegue ejecuta las pruebas de la Pi en la propia placa. Repetir las pruebas de integración pendientes antes de declarar cobertura física completa.

### Cierre del despliegue y evidencias

Versión activa en la Pi 5 el 19 de diciembre de 2026 a las 18:16 CET, `20261219-171501-0b45580047bc`. Commit de software `0b45580`. Se reiniciaron los cuatro servicios activos al cambiar el lanzador común. La comprobación de salud mantuvo preferencias y servicios. La excepción de lectura al parar el proceso antiguo corresponde al PID previo. Tras la activación se comprobó el nuevo proceso en espera, sin reinicios ni excepciones en el intervalo examinado.

- Pasaron 78 pruebas Python de la Pi, 9 del despliegue, 11 del panel y la comprobación de las 15 páginas. Astro sin diagnósticos. Espejo del personaje con 61 fuentes iguales. La prueba Windows del verificador se ejecutó por separado.
- Las instantáneas de estado anterior y posterior pasaron la integridad SQLite de ambas bases. Se compararon 19 conjuntos de datos y ficheros en memoria, incluidos los turnos, hilos, hechos, acciones de memoria, perfil y configuración. Coincidieron. La prueba de perfil ausente declarado pasó. La retirada de un perfil esperado, el servicio vacío y una copia de estado declarada completa fueron rechazados. El original se mantuvo intacto.
- En la Pi se conectaron `Segment` y `Wake.listen` a una entrada sintética con salida contada. Se modificó la ventana de espera durante la intervención. Hubo una única entrega con el tamaño íntegro para 1.717, 1.718, 1.875, 3.750, 9.375, 18.750 y 37.500 bloques hablados más 157 bloques de silencio. En el último caso se entregaron 38.560.768 bytes. Al simular otra reproducción en el bloque 400 no hubo entrega y sí aviso de interrupción. Diez descartes de captura seguidos y una frase final para cada motor residente conservaron el PID y reconocieron el marcador.
- Se mantuvieron modo clásico habilitado, activación por voz, Faster Whisper, Sharvard, ventana de 10 s y pausa de 5 s. No se realizaron llamadas facturables ni se reprodujo audio físico para validar.

**Criterio de seguimiento.** Las comprobaciones de cada fila acreditan las rutas ensayadas. Siguen abiertos los límites de la última columna. En particular, no se declara resuelta la precisión del habla espontánea larga por el mero hecho de recibir todo el PCM. Tampoco se certifica una restauración física, el cierre forzoso de todos los controladores ni una conversación real con el proveedor mediante las simulaciones.
