# Reducir la espera de Lux en conversación clásica

**Alcance.** Plan de ingeniería para solapar captura, Whisper local, diálogo por texto, Piper y salida en la Pi 5.
**Estado al 18 de diciembre de 2026.** Primera implementación desplegada en la Pi 5. Validación parcial. Véanse resultados al final. Los criterios del plan son objetivos, no garantías.
**Punto de partida.** [Uso y configuración](conversation-usage.md) · [Memoria del personaje](../../character/README.md) · [Incidencias](../project/backlog.md).

## Resultado que buscamos

Al soltar el botón, la mayor parte del audio largo ya estará transcrita. Lux esperará a tener la pregunta completa antes de decidir o consultar al modelo. Cuando llegue una primera frase pronunciable, podrá empezar a decirla mientras se genera el resto. El usuario seguirá eligiendo cuándo empieza y termina la entrada. Se conservan pulsación mantenida, bloqueo, cancelación, controles de acceso al turno y preferencias de voz y encendido.

Objetivo exploratorio de 2–4 s desde la suelta hasta la primera palabra audible en conversación habitual. También importa que Lux termine sin pausas artificiales y entienda la última palabra. Mantener el mismo Whisper multilingüe ggml-base.bin, en español, sin reducir modelo ni cuantizarlo. Conservar el modelo de texto configurado, personalidad, recuerdos y las dos voces. GPT Live sigue por su camino actual.

~~~text
tiempo →                  soltar                   primer sonido
captura     ███████████████│                             │
Whisper        ████████████│██ cierre y validación        │
diálogo                    │  contexto → texto ██████████│█████████
Piper                      │                    frase 1 █│██  frase 2 ███
PipeWire                   │                             │██████████████████
~~~

El dibujo expresa dependencias, no una escala de tiempo. El camino crítico tras soltar incluye la cola pendiente de Whisper, el cierre del texto, el contexto, la espera de la primera frase útil, su síntesis y la apertura efectiva de la salida. Los tiempos solapados no se suman dos veces.

## Evidencia y límites

Tres turnos correctos del diario de la Pi antes de activar Piper residente. Segundos desde los eventos de la aplicación. La duración de captura incluye silencios.

| Captura | Whisper | Diálogo completo | Piper | Otros aprox. | Suelta a lanzamiento de reproducción |
|---:|---:|---:|---:|---:|---:|
| 20,03 | 6,30 | 3,17 | 2,07 | 0,02 | 11,56 |
| 43,82 | 12,31 | 1,21 | 2,58 | 0,00 | 16,10 |
| 94,93 | 22,51 | 3,75 | 4,18 | 0,02 | 30,46 |

El diario mide antes de invocar pw-play. Falta medir el primer sonido. Diálogo incluye recuperación, red, generación y escritura. Tres casos no bastan para predecir percentiles. Repetir la referencia con el código actual antes de atribuir mejoras.

- Frase sintética de 5,74 s, cuatro hilos. Whisper tardó 5,22 s, incluidos 3,67 s de codificación acústica y 0,079 s de carga. Con búsqueda simplificada tardó 4,21 s y cometió más errores. Conservar la búsqueda actual como referencia.
- En cinco repeticiones por longitud, Piper residente redujo la mediana de 0,968 a 0,117 s para un segundo hablado, de 1,576 a 0,758 s para siete y de 2,325 a 1,506 s para catorce. Son mediciones sintéticas. La renovación cada tres horas se ensayó acelerada.
- **Riesgo principal.** Si un segundo final de voz obliga a repetir una codificación de 3,67 s, ya casi se ha agotado el presupuesto. Precargar Whisper por sí solo ahorraría muy poco en esa muestra. Dividir en muchos trozos puede aumentar el trabajo total y crear retraso acumulado.

## 0. Instrumentar y fijar una referencia reproducible

Responsables actuales bajo [modules](../../luxos/pi5/modules/). [input.py](../../luxos/pi5/modules/conversation/input.py) arbitra la entrada. [service.py](../../luxos/pi5/modules/conversation/service.py) entrega el turno a un único trabajador. [audio.py de escucha](../../luxos/pi5/modules/listening/audio.py) graba PCM mono de 16 kHz y 16 bits con arecord, cierra el WAV y ejecuta whisper-cli. [dialogue.py](../../luxos/pi5/modules/conversation/dialogue.py) resuelve órdenes, memoria y Responses. [resident.py](../../luxos/pi5/modules/conversation/resident.py) y [audio.py de reproducción](../../luxos/pi5/modules/playback/audio.py) generan y reproducen un WAV completo.

Crear un banco reproducible en experiments/pi5/voice-latency/ y pruebas de regresión en tests/pi5/. Reproducir PCM al ritmo real con reloj monotónico y una suelta simulada, además de ejecutar pruebas rápidas sin espera. Usar directorios temporales, SQLite desechable y respuestas de texto simuladas con tiempos conocidos. Sin micrófono, altavoces ni claves por defecto. Acordar aparte muestras reales, escucha y pruebas con coste. Nunca volcar conversaciones, perfil, claves o audio en Git o en las trazas.

Registrar por turno un identificador efímero, marcas monotónicas relativas, modo, voz, modelo, número de fragmentos y resultados. Separar estos hitos:

1. Pulsación, primer PCM, suelta recibida por la Pi, cierre de captura, última muestra con voz estimada. Medir aparte el retardo del panel con su propio reloj.
2. Inicio y fin de cada ventana, audio pendiente al soltar, texto estable hasta qué muestra, validación final y uso de alternativa completa.
3. Inicio y fin de contexto, salida de la petición, primer texto, primera frase pronunciable, respuesta final, persistencia y reintentos.
4. Cola de Piper, primer WAV listo, envío a PipeWire, primer PCM con señal, drenaje y liberación del turno. Para estimar la primera palabra distinguir silencio inicial y latencia del dispositivo. Validar en el monitor de PipeWire y, si se necesita latencia acústica real, mediante grabación externa sincronizada y acordada.
5. CPU por proceso, RAM, temperatura, reducción térmica de frecuencia, errores, pausas entre frases y coste por turno. Contabilizar por separado arranque frío, cambio de voz y renovación de Piper.

**Salida de fase.** Una tabla por duración y una traza temporal que permitan reconstruir cada espera, con los mismos audios para todas las variantes. Comparar primero contra la versión residente actual.

## 1. Comprobar si Whisper puede ir al día

Primer experimento, antes de modificar captura en producción. Con el binario y modelo instalados, medir cortes de 1, 2, 4, 8, 12, 20 y 30 s extraídos de las mismas grabaciones. Medir cuánto cuesta resolver la cola final con y sin silencio. Separar codificación, decodificación y carga. Contrastar 2, 3 y 4 hilos bajo carga normal. Comprobar si el procesamiento tarda menos que el audio nuevo recibido entre dos pasadas, contando el solape.

Evaluar en este orden:

- Transcribir bloques cerrados por pausas naturales mientras sigue abierta la grabación. Probar pausas de 400–700 ms y bloques de 8–15 s con 1–2 s de solape como puntos de partida. Un detector de actividad solo propone cortes. Nunca termina el turno ni elimina por sí solo una palabra débil.
- Para habla continua, comparar ventanas móviles y una última hipótesis anticipada. Si la suelta llega tras silencio y ya se cubrió toda la voz, reutilizar la última pasada válida. Si hay voz nueva, resolverla aunque cueste tiempo. Medir especialmente frases cortas sin pausa antes de soltar.
- Si domina el coste fijo, investigar por separado el contexto acústico ajustable de la versión instalada de [whisper.cpp](https://github.com/ggml-org/whisper.cpp/blob/master/include/whisper.h). Comprobar qué permite su CLI o API. Evaluarlo solo en banco con los mismos pesos y comparación de exactitud. No presuponer que admite reutilizar estados del codificador entre ventanas.
- Si ninguna variante conserva precisión y holgura de CPU, mantener la pasada completa para casos cortos o ambiguos y usar segmentación solo donde gane. Publicar el mínimo medido y revisar la meta. Descartada la reducción del modelo.

**Decisión.** Medir el tiempo residual al soltar frente a la duración total. Si la cola crece con cada bloque, ampliar el intervalo o descartar esa estrategia. Si la cola final por sí sola supera 4 s, las mejoras posteriores siguen siendo útiles pero no justifican prometer 2–4 s.

## 2. Integrar la transcripción progresiva sin efectos secundarios

- Conservar arecord como único lector. Añadir a Capture lectura incremental del PCM temporal por desplazamiento, en muestras completas. No abrir otro micrófono. Un trabajador separado lee solo datos escritos y mantiene el índice absoluto de muestras. El bucle del botón y las renovaciones del panel nunca esperan a Whisper.
- Una inferencia simultánea como máximo. Acotar la cola de trabajo especulativo a una ventana pendiente reemplazable. Conservar el audio íntegro hasta terminar. Si la Pi se retrasa, reagrupar desde la última muestra confirmada, sin saltarse audio.
- Mantener prefijo confirmado y cola revisable. Alinear palabras por tiempo y texto normalizado entre ventanas. Cerrar solo acuerdos estables fuera del solape. Conservar tildes y puntuación originales y repeticiones intencionales como «no, no». Ante incertidumbre ampliar el tramo revisado o volver a la pasada completa.
- Al soltar, cerrar arecord, drenar el PCM final, validar voz y reconciliar la cola. Nunca enviar parciales a GPT ni ejecutar «olvida», «recuerda», «corrige», «reintenta» o cambios de modo antes del cierre. Una frase como «guarda esto… espera, no» debe llegar completa.
- Al cancelar, perder el control de la captura o apagar conversación, invalidar el identificador, detener y recoger los procesos, descartar resultados tardíos y limpiar ficheros cuando no queden lectores. Diferenciar una cancelación de una suelta normal. Mantener la exclusión de turnos hasta terminar la reproducción.

Primero ejecutar en paralelo lógico de evaluación, sin duplicar inferencias simultáneas en la Pi. Comparar fuera de línea contra transcripción humana y la referencia completa. Medir errores en nombres, negaciones, cifras y última palabra. El texto de referencia de Whisper también puede equivocarse.

## 3. Obtener una respuesta de texto progresiva

Conservar la construcción de contexto, perfil, identidad, recuerdos, historial, modelo y opciones vigentes. Procesar primero órdenes locales. Para respuestas remotas, añadir un lector de [eventos de Responses](https://developers.openai.com/api/docs/guides/streaming-responses) con stream activado y almacenamiento remoto desactivado. Verificar compatibilidad con el modelo configurado en la primera prueba autorizada.

- Separar transporte de interpretación. Leer eventos completos incluso si llegan divididos en bytes UTF-8. Consumir solo texto destinado al usuario, ordenar por salida y evitar duplicar texto al recibir el evento final. Distinguir final completo, respuesta incompleta, rechazo, error y desconexión.
- El trabajador dueño de Dialogue conserva SQLite y construye una sola respuesta canónica. Publica texto por una cola ordenada a la síntesis. Guardar una sola vez al confirmar el final. No abrir conexiones por frase. Mantener el modo pez sin historial persistente y las órdenes locales sin llamada remota.
- Actualmente hay reintento por longitud con 720 y 1200 tokens. Antes del primer audio se puede descartar la generación anterior e intentar de nuevo conforme a la política existente. Una vez oído el inicio, nunca volver a leerlo automáticamente. Ante truncamiento o caída, marcar el turno parcial, avisar sin reiniciar la historia y permitir recuperación explícita. Distinguir texto generado, texto reproducido y reproducción incierta. No introducir fragmentos fallidos como respuestas completas en el contexto.
- Si hace falta ampliar el esquema, diseñar una migración aditiva compatible con el código anterior. Probarla sobre base desechable y copia privada verificada antes de aplicarla. Separar fallo de transporte y fallo de voz después de una respuesta completa. Un fallo de altavoz no debe repetir una orden ni facturar de nuevo.

### Coste de API

Una petición de texto por turno remoto normal. El streaming entrega eventos de esa misma respuesta. [OpenAI factura tokens y herramientas](https://openai.com/index/new-tools-for-building-agents/). A igualdad de modelo, tokens de entrada, caché, salida y herramientas, no se prevé recargo por recibir fragmentos. Whisper, segmentación y Piper siguen en la Pi. No enviar hipótesis parciales ni abrir peticiones por frase. Registrar por intento el uso agregado y los reintentos, sin texto privado. Separar consumo desconocido por desconexión del consumo cero. Comparar el coste por turno terminado incluyendo fallos y reintentos. Un cambio de contexto, longitud o caché puede cambiar la factura.

## 4. Hablar mientras se genera el resto

Crear un segmentador incremental y dos consumidores ordenados, uno de síntesis y otro de reproducción. Fijar voz y frecuencia al empezar la respuesta. Sharvard usa 22 050 Hz y CarlFM 16 000 Hz. Aplicar el cambio del selector a la siguiente respuesta. Mantener la renovación de Piper y su recuperación por síntesis individual.

1. Acumular hasta una frase completa o una pausa sintáctica natural. Probar una primera unidad de 6–16 palabras, sin esperar al mínimo si llega un saludo completo. Proteger decimales, horas, abreviaturas, interrogaciones, comillas, listas y puntos suspensivos. Vaciar el resto al completar. No verbalizar marcas de formato, emojis ni eventos internos.
2. Generar primero pequeños WAV con la interfaz residente existente. Mientras suena el primero, preparar el siguiente. Empezar con dos fragmentos pendientes y medir la reserva en segundos. Evitar que un consumidor lento bloquee la lectura de red. Conservar texto pendiente dentro del límite de respuesta y acotar audio en memoria.
3. Usar una única salida PCM de PipeWire por respuesta para evitar aperturas y cortes entre frases. Verificar formato, canales y volumen de la reproducción clásica. Conservar las pausas de la voz. Ajustar el búfer inicial según los huecos medidos. La salida del reproductor y el volumen de prueba de altavoces no forman parte del turno.
4. Si el primer fragmento sigue siendo lento, evaluar PCM incremental de Piper en una fase aparte. Medir la prosodia con frases cortadas frente al WAV completo. Evitar cambiar el carácter de Lux para forzar frases breves.
5. Ante fallo, cancelar productores, descartar audio pendiente de ese turno y liberar el control. Si ya hubo sonido, no duplicar el contenido. Mantener el bloqueo hasta que PipeWire drene el último fragmento, incluso si GPT ya terminó.

## 5. Validación y despliegue gradual

| Prueba | Criterio propuesto |
|---|---|
| Latencia | Informar mediana y percentil 95 por duración. Aspirar a mediana ≤4 s y p95 ≤6 s en turnos habituales. Mostrar por separado monólogos y arranques fríos. |
| Precisión | Comparar tasa de error por palabra y revisión humana ciega. Rechazar cualquier regresión observada en órdenes críticas, cifras, negaciones o finales. Sin recortes ni repeticiones en uniones. |
| Continuidad | Cero frases perdidas, duplicadas o de otro turno. Medir silencios añadidos por falta de audio, con objetivo inicial de menos de 200 ms por unión sin contar pausas expresivas. |
| Personaje | Misma identidad, recuperación y modo pez. Historia larga, saludo horas después, continuación solicitada, reintento y memoria explícita. Verificar filas y contexto del siguiente turno. |
| Resistencia | Caída de red antes y después de hablar, límite de tokens, Piper reiniciado, salida desconectada, cancelación, pestaña perdida y apagado. Sin bloqueo permanente ni reactivación al reiniciar. |
| Recursos | Sesión de más de tres horas con renovación real y carga concurrente del panel. Sin cola creciente ni degradación térmica sostenida. Comprobar memoria antes y después. |

Usar al menos 30 repeticiones locales por grupo para explorar y 100 por grupo para estimar la cola con más confianza. Separar entradas de 2–6, 15–25, 40–60 y 90–120 s, con silencio, ruido, habla seguida y pausas. Incluir ambos modos de botón y ambas voces. Comparar sobre las mismas muestras alternando el orden. Para red real, acordar un lote pequeño con coste acotado y publicar su tamaño sin extrapolar percentiles de una muestra escasa.

**Orden de entrega.** Un commit por fase verificable. Primero trazas y coste residual de Whisper. Después integrar la variante ganadora. Probar por separado diálogo progresivo con receptor simulado y síntesis por frases con texto local. Unirlos al final. Cada mejora tendrá un ajuste independiente, desactivado inicialmente, con la ruta clásica actual como referencia y vuelta atrás. No crear un tercer modo de conversación.

Antes de publicar, revisar diferencias entre Windows y Pi, actualizar el espejo del personaje, verificar respaldo privado y probar recuperación, ejecutar pruebas de voz, documentación y las del panel si cambia. Desplegar con voz en reposo y respetar encendido, modo y voz elegidos. Si falla una fase, desactivar solo esa variante, conservar los datos y contrastar con la referencia. Registrar resultados y limitaciones en la ficha del ensayo y enlazarla desde esta página. Solo marcar validación física cuando el usuario confirme la escucha.

## Primera implementación · 18 de diciembre de 2026

[Configuración y vuelta atrás](conversation-usage.md). La [captura](../../luxos/pi5/modules/conversation/progressive.py) de diciembre de 2026 divide preferentemente en silencio. Para whisper.cpp busca desde 10 s o desde 4 s con HiTZ. Si no encuentra pausa a los 25 s elige un mínimo de energía de los últimos 5 s. Faster busca entre 10 y 16 s y confirma cada paquete. Surus procesa el flujo. Una frontera sin silencio puede afectar al reconocimiento de una palabra. Los resultados históricos siguientes corresponden a sus versiones originales.

[Salida](../../luxos/pi5/modules/conversation/streaming.py). Eventos SSE a frases, un productor Piper y hasta dos bloques de PCM esperando al consumidor pw-cat. La selección de voz se fija por respuesta. El texto completo se guarda una vez en el hilo del diálogo. Tras encolar la primera frase se inhibe el reintento automático por longitud, incluso antes de oírla, para evitar repeticiones. Si se corta el flujo se avisa y el turno normal sigue pendiente. No se ha modificado el esquema SQLite ni se guarda un cursor de audio. Un fallo de salida puede dejar una respuesta completa guardada y solo parcialmente oída.

| Audio sintético (s) | Base habitual (s) | Contexto acústico experimental (s) |
|---:|---:|---:|
| 1 | 4,48 | 3,20 |
| 2 | 4,23 | 0,85 |
| 4 | 4,50 | 1,29 |
| 8 | 5,40 | 2,40 |
| 12 | 6,29 | 3,32 |
| 20 | 10,00 | 5,95 |
| 30 | 8,54 | 8,57 |

Una pasada por variante con cuatro hilos y los mismos pesos. El barrido usó -ac igual a 50 por segundo más 100, hasta 1500. En 1 s produjo una repetición falsa y en 20 s cambió palabras. Queda apagado. El prototipo posterior con mínimo 400 y margen 125 sigue sin validar. No extrapolar a voz humana.

[Ensayo reproducible](../../experiments/pi5/voice-latency/bench.py) desde el entorno de la Pi con PYTHONPATH=luxos/pi5 y el entorno de voz. Grabación sintética reproducida a ritmo real de 19,18 s. Bloque de 12,50 s resuelto en 6,09 s durante la entrada. Tras soltar quedaron 6,68 s de audio y 5,23 s de espera frente a 6,85 s para la pasada completa. Mismas palabras, distinta puntuación. Sin red ni historial real. En otra prueba con primera frase inmediata y Piper caliente, el primer envío al sumidero virtual tardó 0,144 s en Sharvard y 0,096 s en CarlFM. No incluye GPT ni latencia acústica.

31 pruebas en Linux, incluidas las de [flujo y memoria aislada](../../tests/pi5/test_latency.py). Comprobados arranque, preferencias y archivos instalados. Respaldo privado de estado antes del cambio verificado en Windows, dos bases íntegras. Sin llamadas de pago durante el ensayo.

**Al retomar.** Medir turnos reales coordinados con el usuario, una consulta breve y otra larga con pausas. Revisar cierre PCM, segundos adelantados, texto definitivo, primer texto, primera frase, primer PCM y final en el diario. Confirmar calidad del último tramo y cadencia con ambas voces. Pendientes muestras amplias, coste real, precisión humana, pausas acústicas, resistencia de tres horas y habla continua sin silencios. No declarar alcanzada la meta de 2–4 s.

## Pruebas de conversación · 20 de diciembre

1. **Turnos y silencio.** Un solo turno al decir el nombre seguido de una petición, con o sin pausa. Probar los cinco ajustes, el borde exacto, nombre solo, palabras parecidas, ruido, continuación, despedida, cancelación y captura larga. El final automático debe esperar el umbral elegido. Tras «Lux» solo, se acepta que «Dime» espere ese mismo tiempo.
2. **Sentido e historial.** Probar pedidos breves, preguntas con varias condiciones y explicaciones largas. Comprobar qué texto llega a la respuesta, si el modelo necesita aclaración y si conserva el hilo. Distinguir audio que llegó al usuario, fallo y respuesta parcial. «Reintenta» debe recuperar el texto disponible sin pedirlo de nuevo a la API. Una despedida citada no cierra el turno.
3. **Voz y errores.** Comprobar salida completa y en orden, voz seleccionada, retención de finales, fallos de reconocimiento, API, motor de voz y salida de audio. En el recorrido por frases, el fallo de síntesis conserva el estado de entrega real y se anuncia mediante Piper si el dispositivo sigue disponible. El aviso no se guarda como respuesta conversacional.
4. **Tiempos.** Medir habla, pausa elegida, cierre STT, primera frase del modelo, primer PCM y final. Con audio sintético y API sustituida, las cifras miden el circuito local. Para validar naturalidad, repetir con habla espontánea y distintas distancias, y escuchar sin ver el texto. Evaluar si se respetó la intención y si la conversación pudo continuar. La rapidez se valora después de esos resultados.

### Resultado en Pi 5

La regresión con la lógica anterior falló en 46 escenarios de la nueva matriz de invocación. Con el cambio pasan 60 combinaciones de pausa y duración tras «Lux», los cinco bordes de nombre solo y la recuperación con «reintenta» tras simular caída del sintetizador. La entrega fallida no entra en el historial empleado para conversar. El aviso Piper se comprobó con salida simulada. La versión 30278af quedó activa con HiTZ, Pocket Lola y la pausa de cinco segundos que ya tenía el usuario.

En una segunda prueba se alimentaron buffers sintéticos de 1,72 s, 5,93 s y 38,14 s con una cola rápida, un segundo de silencio al final y respuesta de texto fija. La salida Phonon se dirigió a un sumidero silencioso. Se mide desde el cierre de la captura. La prueba no incluye GPT, los cinco segundos de espera de la instalación ni salida física. El inicio de un motor y la carga simultánea de la Pi pueden influir. Son muestras individuales.

| STT | Entrada | Cierre STT | Primer PCM | Fin estimado del audio | Conservó el final |
| --- | ---: | ---: | ---: | ---: | --- |
| Base | 1,72 s | 6,63 s | 7,81 s | 11,09 s | Sí |
| Base | 5,93 s | 10,72 s | 11,87 s | 17,87 s | Sí |
| Base | 38,14 s | 16,87 s | 17,38 s | 27,70 s | Sí |
| HiTZ | 1,72 s | 1,58 s | 1,89 s | 5,17 s | Sí |
| HiTZ | 5,93 s | 2,33 s | 2,99 s | 8,99 s | Sí |
| HiTZ | 38,14 s | 15,10 s | 15,57 s | 25,89 s | Sí |
| Faster | 1,72 s | 2,59 s | 2,92 s | 6,20 s | Sí |
| Faster | 5,93 s | 2,55 s | 3,27 s | 9,27 s | Sí |
| Surus | 1,72 s | 5,21 s | 5,56 s | 8,84 s | Sí |
| Surus | 5,93 s | 0,98 s | 1,71 s | 7,71 s | No. Omitió toda la segunda parte. |
| Base Q8 | 1,72 s | 1,57 s | 1,88 s | 5,16 s | Sí |
| Base Q8 | 5,93 s | 2,23 s | 2,92 s | 8,92 s | Sí |

Conservar el final no equivale a transcripción exacta. La muestra media produjo sustituciones como «ocupa» por «ocurra». La naturalidad del diálogo, las interrupciones durante la propia voz de Lux, las distancias, el ruido real, el acento y los turnos completos con GPT quedan pendientes de comprobar con conversación hablada.
