# Invocar a Lux por voz

**Estado al 18 de diciembre de 2026.** Primera implementación en clásico. Los objetivos del plan original se contrastan con el registro siguiente.
**Alcance.** Hablar con el personaje de Lux a distancia, sin abrir la web, con control explícito sobre la escucha permanente.
**Contexto.** [Ensayo retirado](../experiments/voice-wake-word.md) · [Controles actuales](conversation-usage.md) · [Conversación progresiva](conversation-latency.md).

## Primera versión y límites de validación

- El selector guarda off, test u on en Configuración → Conversación. El modo test cuenta candidatos sin reproducir audio, transcribir ni contactar con GPT. Las pulsaciones manuales siguen siendo turnos normales. El contador es volátil y acumulado desde el arranque de voz.
- Vosk 0.3.45 ARM64 con gramática española limitada y Silero VAD 6.2.1 en el entorno ONNX de Piper. Instalación adicional con `python deploy/pi5/send.py wake-assets` antes de desplegar sobre un entorno anterior. Bootstrap incluye el paso. Modelos y biblioteca verificados por hash. El proceso se descarga al apagar el detector.
- Bloques de 32 ms, 256 ms de margen inicial, decisión sobre el primer segundo o tras 416 ms de silencio. Umbral inicial de confianza 0,72. El aviso por nombre aislado respeta la pausa de habla configurada. La regla anterior de 670 ms podía cerrar el micrófono entre el nombre y la petición. «Pausa al hablar» permite 1 s (inicial), 2 s, 3 s, 4 s o 5 s. Se lee al empezar cada intervención y se redondea al siguiente bloque de 32 ms. Es independiente del tiempo entre turnos. Escucha posterior a «Dime» de 6 s en respuesta única. En conversación se aplica la ventana elegida. Una vez iniciada la petición ya no vence al minuto. Umbrales internos pendientes de calibración. Durante reproducción ALSA se suspende la escucha. El inicio manual solo toma prioridad mientras se espera la voz.
- Primera prueba física en modo silencioso. Dos detecciones en una tanda mixta y cero nuevas en tres llamadas aisladas. Se añaden contadores de inicio de voz, nombre parecido, candidato débil, tardío y otros descartes, sin transcripciones.
- En la Pi, audio sintético de Piper por tubería sin altavoces. Se corrigieron tiempos acumulados de Vosk creando un reconocedor por intervención y reutilizando el modelo. En una pasada se clasificaron nombre solo, dos peticiones y cinco negativos. Pendiente validar con el micrófono real, medir consumo y estimar falsos positivos. No se ha comparado todavía con vocabulario libre.

### Comparación simultánea con el micrófono de la Pi

El 18 de diciembre, cuatro «Lux» y tres negativos (luz, Lucas, enciende la luz) procesados en memoria, sin conservar audio. Comparación de la primera hipótesis y confianza ≥ 0,72 en cada variante.

| Gramática | PCM original | Pico normalizado a 26 000, hasta ×10 |
| --- | --- | --- |
| Amplia inicial | 2/4 | 3/4 |
| lux, luz, lucas y desconocido | 4/4 | 4/4 |

Ninguna variante eligió Lux en los tres negativos. En la compacta normalizada las cuatro confianzas redondearon a 1. Se elige esta combinación para repetir en el flujo real. La normalización es privada de Vosk. No garantiza una tasa de acierto con otras frases, distancias o ruido. La primera invocación real produjo «Dime» confirmado por el usuario. La tarjeta USB mantenía RUNNING después de que pw-play terminase y la ventana posterior se cancelaba. Se reprodujo con PCM de ceros y se añadió la comprobación de enlaces activos de PipeWire con pw-link. La versión dd2b572 de la Pi 5 completó la secuencia de detección, aviso, nueva captura, procesamiento, reproducción y regreso a espera. El usuario confirma funcionamiento inicial. En un turno se midieron 5,374 s al primer texto y 5,636 s al primer envío PCM desde el cierre de captura, con reproducción terminada a los 10,263 s. El tiempo incluye procesamiento local y remoto y no mide la primera muestra audible. La auditoría y las 15 páginas pasaron.

Queda afinar con repeticiones a diferentes distancias, ruido y televisión, probar «Lux» unido a la petición, verificar silencios y falsos positivos prolongados y medir la latencia por etapas. No se ha certificado fiabilidad nocturna. El usuario dejó activadas las respuestas.

## Comportamiento que debe percibir José Antonio

| Situación | Respuesta esperada |
| --- | --- |
| «Lux» y una pausa | Dice «Dime» con la voz elegida y espera la petición. No llama al modelo ni guarda un turno por el saludo. |
| «Lux, ¿sigues ahí?» sin separación | Responde directamente como Lux. Conserva la pregunta desde la primera sílaba. |
| «Lux…» y la pregunta empieza dentro de la pausa configurada | Conserva toda la entrada en una captura. Si la pausa se agota y ya empieza el aviso, el micrófono vuelve a abrirse al terminar de sonar. |
| «Dime» y nadie contesta | Tras 6 s sin empezar a hablar vuelve a esperar el nombre en silencio. |
| «Enciende la luz», «Lucas», «he hablado con Lux» | No iniciamos conversación. En la primera versión se exige el nombre al comienzo de una intervención. |
| Lux termina de contestar | Vuelve a esperar «Lux». Una respuesta pide el nombre en cada turno. En Conversación vuelve a escuchar tras la salida hasta el silencio configurado o una despedida independiente. Ambas conservan el hilo clásico. |

El nombre es **Lux**. No imponer «Oye Lux» ni convertir cualquier «luz» transcrita en activación. Si ambas pronunciaciones resultan indistinguibles para este micrófono, medir el compromiso y decidir con el usuario. Una voz grabada diciendo «Lux» también podría activar el sistema. El detector no autentica a quien habla ni concede permiso de movimiento.

## Configuración y control manual

En **Configuración → Conversación**, añadir el interruptor **Activar por voz al decir «Lux»**, con estado visible también en Conversación. Guardar la preferencia junto a enabled y mode mediante preference.py y el resolutor del proyecto. Valor inicial apagado. Aplicarlo sin recargar la web. Exponer por separado la elección guardada, la actividad real y el motivo de indisponibilidad.

| Conversación | Invocación | Micrófono y botón web |
| --- | --- | --- |
| Apagada | Cualquiera | Servicio parado, micrófono liberado. Guardar la elección sin encender el servicio. |
| Clásica | Apagada | Botón web habitual con pulsación, bloqueo, envío y cancelación. Micrófono cerrado en reposo. |
| Clásica | Encendida | Escucha local sin navegador. El botón sigue disponible y tiene prioridad mientras espera el nombre o confirma un candidato. |
| GPT Live | Cualquiera | Sigue con su inicio y fin manuales. Mostrar la preferencia como inactiva y conservarla para el modo clásico. |

Apagar la escucha cancela el candidato o captura automática pendiente, descarta el búfer y libera la entrada. Un turno manual en curso sigue intacto. Si la petición ya se envió, dejar acabar esa respuesta sin rearmar. No interrumpir una respuesta en marcha con otro turno. Cerrar la pestaña solo cancela la entrada manual de esa pestaña. Tras reiniciar, respetar ambos interruptores. Si falla el detector, liberar la captura, mostrar el fallo y permitir el botón si hay micrófono.

Mostrar «Esperando a Lux», «Escuchando», «Pensando», «Hablando», «En pausa por reproducción» o el fallo real. Ofrecer sensibilidad, espera tras el nombre y silencio de fin de frase con valores restaurables una vez calibrados. La pausa visual del panel no cambia la escucha.

## Software y selección del detector

El ensayo antiguo falló sin diagnóstico registrado. Primero separar detección, captura, transcripción y reproducción para poder localizar el fallo.

1. **Primera prueba con [Vosk](https://alphacephei.com/vosk/) y [vosk-model-small-es-0.42](https://alphacephei.com/vosk/models)**. Español local, modelo de 39 MB para Raspberry Pi, Apache 2.0. El tamaño de descarga no predice la RAM. Comprobación reproducible del [ZIP oficial](https://alphacephei.com/vosk/models/vosk-model-small-es-0.42.zip) en memoria mediante la tabla binaria de Gr.fst. La búsqueda de longitud, palabra e identificador dio lux 15270, luz 15271 y [unk] 99994. Verificar de nuevo con vosk_model_find_word al integrar. Esto resuelve la duda de vocabulario, queda por medir la pronunciación. Comparar decodificación libre y gramática con competidores «luz», «Lucas», «lunes», desconocidos y el nombre. Una gramática que solo admite «Lux» fuerza coincidencias. Comparar resultados parciales estables con el final y marcas de palabra. Nunca enviar por un parcial aislado.
2. **[Silero VAD mediante ONNX](https://github.com/snakers4/silero-vad/wiki/FAQ)** para distinguir voz y silencios a 16 kHz en ARM. Mide cuándo se habla. No identifica el nombre. Comparar el coste de Vosk continuo frente a alimentarlo solo durante voz con margen previo. Validar que el filtrado no elimina «Lux» breve. Mantener el Whisper elegido para entender la petición completa.
3. **Si Vosk falla**, comparar con un detector acústico personalizado. [Porcupine](https://picovoice.ai/docs/porcupine/) soporta Pi 5 y modelos por plataforma, requiere cuenta y AccessKey. Comprobar aceptación de «Lux» en español, licencia, coste y funcionamiento sin red antes de elegirlo. El fabricante [advierte de los nombres breves](https://picovoice.ai/docs/tips/choosing-a-wake-word/). No abrir cuentas ni cambiar la frase por defecto. [microWakeWord](https://github.com/OHF-Voice/micro-wake-word) permite entrenar un detector propio con positivos reales y sintéticos y negativos difíciles, con mayor trabajo de entrenamiento. [openWakeWord](https://github.com/dscripka/openWakeWord) documenta soporte principal en inglés. No asumir que trae un modelo español listo.
4. Usar Whisper sobre clips acotados como referencia de precisión o segunda verificación de candidatos dudosos si mejora los resultados. Evitar transcribir toda la habitación repetidamente. Medir carga y latencia antes de añadir una segunda pasada.

## Integración propuesta en luxos/pi5/modules/conversation

- **Una captura**. Hoy service.py crea Capture o ProgressiveCapture por pulsación y comprueba process.poll(). Separar el origen PCM del ciclo de vida del turno. Con escucha habilitada un lector ALSA único entrega mono PCM16 a 16 kHz. Un búfer circular de 2 s ocupa 64 000 bytes. Marcar los bloques por índice de muestra y reloj monotónico. El lector nunca espera a Whisper, red ni TTS. Ante desbordamiento, descartar el turno incompleto y señalarlo.
- **Detección**. En wake.py mantener el detector y VAD con estado por intervención. Registrar inicio de voz y candidato. Al primer candidato fijar el inicio en el búfer y seguir acumulando mientras se confirma. Exigir nombre al inicio y descartar coincidencias tardías en una conversación ajena. No esperar al final de toda la frase para empezar a conservarla.
- **Captura**. Para petición seguida, pasar desde el comienzo de la intervención con un margen de 200 ms, una sola vez, y anexar bloques nuevos sin huecos. En progressive.py aceptar el flujo ya abierto. Si Whisper transcribe el nombre, quitar únicamente el vocativo inicial verificado. Nunca borrar otras menciones ni eliminar la primera palabra de la petición si Whisper omitió «Lux».
- **Separar las dos rutas**. Probar 650 ms de silencio tras el nombre como punto de partida. Si hay voz posterior o duda en los límites, verificar el clip localmente antes de decir «Dime». Si solo hay nombre, reproducir «Dime» local mediante el renderizador residente seleccionado. Esperar al fin físico de reproducción, descartar cola de eco y abrir la ventana de respuesta. Medir respuestas que empiezan encima del aviso. La primera versión no promete escucha simultánea al altavoz.
- **Fin de turno**. Usar el silencio final elegido, sin enviar una frase truncada por edad. No cambiar los límites manuales. Entregar a TurnWorker una sola vez, preservando diálogo, memoria, modo pez, streaming y voz. Silencio o transcripción vacía no genera petición. Tras error limpiar y volver al estado permitido por la preferencia vigente.
- **Arbitraje**. En input.py coordinar manual y automático con propietario e identificador de turno. Invalidar eventos tardíos al cancelar o cambiar de modo. Mantener un solo trabajador. Durante pruebas de audio, reproductor, mensajes de voz y TTS, suspender detección y vaciar audio antiguo antes de rearmar. Revisar todas las salidas y su señal de fin. Implica que con música de Lux sonando no se podrá invocar por voz inicialmente. Si hace falta hablar encima, evaluar cancelación de eco con referencia de salida en otra fase.
- **Privacidad y recuperación**. En reposo solo RAM local, sin guardar ambiente, transcripciones ni enviarlas a la API. Persistir únicamente las peticiones aceptadas según la política actual. Diagnóstico con contadores y tiempos, sin contenido. Reconexión con espera progresiva ante retirada del USB. Al apagar, limpiar colas y modelos. La escucha no depende de la Pico, del PC ni de la pestaña.

## Ejecución y criterios de decisión

1. **Banco sin sonido**. Verificar arquitectura, versión Python y paquetes ARM64 disponibles en la Pi. Fijar dependencias y hash de modelo, usar las rutas de despliegue. Probar detector aislado sin GPT, Piper ni escritura de memoria. Coordinar con el usuario cuándo empezar a escuchar. Usar grabaciones temporales solo con autorización y separar calibración de evaluación.
2. **Medir**. En mesa, a 1 m y desde la cama, probar 10 nombres solos y 10 peticiones seguidas por posición. Variar pausas, volumen y ruido. Incluir «Lux, ¿qué hora es?», «Lux, apaga la luz» y frases con pausas internas. Evaluar aparte 60 negativos difíciles, TV, música y la propia voz de Lux. Contar aciertos, omisiones, falsos positivos por hora, dobles disparos, palabras cortadas y «Dime» indebidos. Comparar CPU, RSS, temperatura y pérdidas de audio frente a reposo manual en las mismas condiciones.
3. **Objetivos iniciales, pendientes de medición**. Al menos 57/60 activaciones y 18/20 por posición, cero dobles turnos y cero primeras palabras cortadas. Medir mediana y p95 desde fin del nombre hasta «Dime» audible (objetivo p95 inferior a 1,5 s) y desde fin de pregunta hasta primera voz, separando espera VAD, Whisper, GPT y TTS. Aspirar a cero disparos en 8 h de ambiente en modo silencioso. Una noche limpia no garantiza la tasa a largo plazo. Si falla, revisar errores por distancia y comparar motores con las mismas muestras antes de decidir.
4. **Integrar**. Pruebas automáticas con audio simulado, reloj controlado, API y voz falsas. Cubrir pausas a ambos lados del umbral, cortes USB, cancelación, carreras con la web, cambios de modo, caída de red, reinicio, ausencia de autoactivación y cero llamadas por «Lux» solo. Verificar desde la web botón mantenido y bloqueado con escucha apagada y encendida. Confirmar que apagar libera ALSA y deshabilita el detector tras reiniciar.
5. **Publicar cuando se autorice la implementación**. Sincronizar y comprobar el espejo del personaje, ejecutar pruebas y build, usar el despliegue versionado habitual. Mantener apagado por defecto. Avisar antes de sonido y acordar prueba real con el usuario. Registrar resultados y decisión en la ficha experimental. Para volver al uso manual basta apagar la invocación. Una regresión de software se revierte por versión preservando memoria y preferencias.

**Siguiente paso.** Medir el detector de «Lux» en silencio antes de conectar respuestas. El usuario decide cuándo se considera validado.
