# Invocar a Lux por voz

**Alcance.** Detectar «Lux», distinguir aviso local de pregunta y decidir si se abre otro turno.
**Estado.** Disponible en conversación clásica. Comportamiento revisado con la versión `ba9a203` del 20/12/2026. La [última lectura del panel](../project/current-state.md) es una observación fechada, no un valor impuesto.

## Comportamiento vigente

En **Configuración → Conversación**, el usuario elige el encendido, el modo y la invocación por nombre. Los tres se guardan por separado. [Uso de conversación](conversation-usage.md) describe la captura manual y los selectores de voz.

| Elección | Qué hace Lux |
| --- | --- |
| Conversación apagada | La unidad queda detenida. Se conservan las preferencias. |
| Clásico, invocación apagada | Se puede hablar con el botón web. El detector no ocupa el micro en reposo. |
| Clásico, prueba silenciosa | Cuenta candidatos de forma local sin enviar el audio de detección a STT de conversación, GPT ni altavoces. El botón manual sigue generando turnos normales. |
| Clásico, invocación encendida | Escucha sin navegador. El botón está disponible en espera. Se suspende la detección durante la reproducción de Lux. |
| GPT-Live · Legacy | Inicio y fin manuales. La preferencia de invocación queda disponible para volver al modo clásico. |

### Tres esperas que conviene distinguir

- **Pausa al hablar** (`pauseMs`). Silencio para dar por terminada una intervención. Se eligen 1, 2, 3, 4 o 5 s. Se fija al empezar a hablar y se redondea al siguiente bloque de 32 ms. También se respeta después del nombre aislado. Una pausa larga elegida por el usuario forma parte de la espera percibida.
- **Después de «Dime»**. Una respuesta abre hasta 6 s para empezar a hablar. En modo Conversación se aplica la ventana elegida. Al empezar, manda la pausa al hablar. El aviso es local, usa la voz de avisos y no añade un turno a la memoria.
- **Después de una respuesta** (`follow`). Cero vuelve a esperar el nombre. Con 5, 10, 15, 20, 30, 45 o 60 s se admite una intervención nueva sin repetir «Lux» después de una respuesta automática correcta. El silencio termina la sesión. Una despedida independiente también la cierra. El botón y Live usan sus propios controles.

Con `pauseMs=5000` y `follow=0`, por ejemplo, Lux da cinco segundos para acabar una pregunta. Después de contestarla espera otra invocación. Ninguno de esos ajustes limita a cinco segundos la longitud de una historia.

### Qué comprobar si parece que ignora al usuario

1. Leer `GET /api/settings/conversation` y contrastar `enabled`, `running`, `mode`, `effective`, `wake`, `follow` y `pauseMs`. Consultar `/api/settings/stt` y `/api/settings/voice` para los motores y avisos. Evitar cambiar preferencias durante el diagnóstico.
2. En la Pi, [Silero y Vosk](../../luxos/pi5/modules/conversation/detector.py) detectan voz y validan el candidato inicial. Vosk usa una copia normalizada para el nombre. El STT de la petición y la [captura del micro](../experiments/usb-audio-piper.md#captura-ganancia-y-agc) son etapas distintas. Una coincidencia de nombre requiere confianza mínima de 0,72 y comienzo dentro de los primeros 450 ms del candidato. La decisión inicial a los 32 bloques o 13 de silencio no cierra la petición.
3. [El coordinador](../../luxos/pi5/modules/conversation/wake.py) decide entre aviso y turno. «Lux, ¿sigues ahí?» debe llegar como una sola petición. Si se agota la pausa tras «Lux», suena «Dime» y el micro vuelve a abrirse después del aviso. Hablar encima puede perder palabras. La antigua regla de unos 670 ms se retiró. [Regresión y mediciones](conversation-latency.md#pruebas-de-conversación--20-de-diciembre).
4. Si hay detección y falta sonido, separar el [aviso local](../../luxos/pi5/modules/playback/audio.py), la generación, la síntesis, la salida USB y la alimentación del ampli. «Automático» en avisos puede usar Piper aunque el usuario haya elegido Pocket para la conversación. La voz de una respuesta puede diferir del «Dime».
5. Registrar la fase observada, la versión y los ajustes de esa toma. Reservar las pruebas reales para una sesión con el propietario. [Incidencias corregidas](conversation-audit-2026-12-19.md#seguimiento).

El nombre es **Lux**. No imponer «Oye Lux» ni convertir cualquier «luz» transcrita en activación. Si ambas pronunciaciones resultan indistinguibles para este micrófono, medir el compromiso y decidir con el usuario. Una voz grabada diciendo «Lux» también podría activar el sistema. El detector no autentica a quien habla ni concede permiso de movimiento.

## Evidencia histórica del 18 de diciembre

El [primer intento retirado](../experiments/voice-wake-word.md) precedió al detector actual. Se usaron Vosk 0.3.45 ARM64 con gramática española limitada y Silero VAD 6.2.1 en el entorno ONNX de Piper. El [bootstrap](../installation/recovery.md#preparar-el-destino-nuevo) ya incorpora esos recursos.

- Primera prueba física en modo silencioso. Dos detecciones en una tanda mixta y cero nuevas en tres llamadas aisladas. Se añaden contadores de inicio de voz, nombre parecido, candidato débil, tardío y otros descartes, sin transcripciones.
- En la Pi, audio sintético de Piper por tubería sin altavoces. Se corrigieron tiempos acumulados de Vosk creando un reconocedor por intervención y reutilizando el modelo. En una pasada se clasificaron nombre solo, dos peticiones y cinco negativos. La comparación siguiente documenta el contraste con micrófono real. No mide falsas activaciones por hora.

### Comparación simultánea con el micrófono de la Pi

El 18 de diciembre, cuatro «Lux» y tres negativos (luz, Lucas, enciende la luz) procesados en memoria, sin conservar audio. Comparación de la primera hipótesis y confianza ≥ 0,72 en cada variante.

| Gramática | PCM original | Pico normalizado a 26 000, hasta ×10 |
| --- | --- | --- |
| Amplia inicial | 2/4 | 3/4 |
| lux, luz, lucas y desconocido | 4/4 | 4/4 |

Ninguna variante eligió Lux en los tres negativos. En la compacta normalizada las cuatro confianzas redondearon a 1. Se eligió esta combinación para repetir en el flujo real. La normalización es privada de Vosk. No garantiza una tasa de acierto con otras frases, distancias o ruido. La primera invocación real produjo «Dime» confirmado por el usuario. La tarjeta USB mantenía RUNNING después de que pw-play terminase y la ventana posterior se cancelaba. Se reprodujo con PCM de ceros y se añadió la comprobación de enlaces activos de PipeWire con pw-link. La versión dd2b572 de la Pi 5 completó la secuencia de detección, aviso, nueva captura, procesamiento, reproducción y regreso a espera. El usuario confirma funcionamiento inicial. En un turno se midieron 5,374 s al primer texto y 5,636 s al primer envío PCM desde el cierre de captura, con reproducción terminada a los 10,263 s. El tiempo incluye procesamiento local y remoto y no mide la primera muestra audible. La auditoría y las 15 páginas pasaron.

## Evaluación pendiente

Repetir con el micrófono real solo cuando lo pida el propietario. Separar nombre solo, pregunta unida, pausa interna, continuación y despedida. Incluir «luz», «Lucas», «enciende la luz», voces de televisión y ruido de fondo. La señal de inicio y la duración se acuerdan antes de cada serie. Durante la prueba silenciosa contar candidatos sin almacenar audio ambiente.

Como propuesta inicial se consideraron diez nombres y diez peticiones por posición (mesa, un metro y cama), 60 negativos y una ventana larga para falsos positivos. La referencia de 57/60 aciertos y 18/20 por posición fue un objetivo. La comparación de cuatro nombres no certifica fiabilidad nocturna. Comparar mediana y p95 separando silencio elegido, detección, STT residual, modelo, primer PCM y primera muestra audible. Un objetivo de 1,5 s para el aviso presupone una pausa compatible.

## Alternativas estudiadas en el diseño inicial

1. **Selección inicial de [Vosk](https://alphacephei.com/vosk/) y [vosk-model-small-es-0.42](https://alphacephei.com/vosk/models)**. Español local, modelo de 39 MB para Raspberry Pi, Apache 2.0. El tamaño de descarga no predice la RAM. Comprobación reproducible del [ZIP oficial](https://alphacephei.com/vosk/models/vosk-model-small-es-0.42.zip) en memoria mediante la tabla binaria de Gr.fst. La búsqueda de longitud, palabra e identificador dio lux 15270, luz 15271 y [unk] 99994. Esto resuelve la duda de vocabulario, queda por medir la pronunciación. Comparar decodificación libre y gramática con competidores «luz», «Lucas», «lunes», desconocidos y el nombre. Una gramática que solo admite «Lux» fuerza coincidencias. Comparar resultados parciales estables con el final y marcas de palabra. Nunca enviar por un parcial aislado.
2. **[Silero VAD mediante ONNX](https://github.com/snakers4/silero-vad/wiki/FAQ)** para distinguir voz y silencios a 16 kHz en ARM. Mide cuándo se habla. No identifica el nombre. Comparar el coste de Vosk continuo frente a alimentarlo solo durante voz con margen previo. Validar que el filtrado no elimina «Lux» breve. Mantener el Whisper elegido para entender la petición completa.
3. **Si Vosk no basta en una evaluación futura**, comparar con un detector acústico personalizado. [Porcupine](https://picovoice.ai/docs/porcupine/) soporta Pi 5 y modelos por plataforma, requiere cuenta y AccessKey. Comprobar aceptación de «Lux» en español, licencia, coste y funcionamiento sin red antes de elegirlo. El fabricante [advierte de los nombres breves](https://picovoice.ai/docs/tips/choosing-a-wake-word/). No abrir cuentas ni cambiar la frase por defecto. [microWakeWord](https://github.com/OHF-Voice/micro-wake-word) permite entrenar un detector propio con positivos reales y sintéticos y negativos difíciles, con mayor trabajo de entrenamiento. [openWakeWord](https://github.com/dscripka/openWakeWord) documenta soporte principal en inglés. No asumir que trae un modelo español listo.
4. Usar Whisper sobre clips acotados como referencia de precisión o segunda verificación de candidatos dudosos si mejora los resultados. Evitar transcribir toda la habitación repetidamente. Medir carga y latencia antes de añadir una segunda pasada.

El plan de integración inicial y sus hipótesis de 650 ms se conservan en el historial Git de esta ficha. Para los umbrales vigentes prevalecen las preferencias y el código de la revisión instalada.
