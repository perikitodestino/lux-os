# Trabajo pendiente

## Ensayo de voz con GPT-Live-1.1

El usuario quiere probar voz a voz con una pulsación para iniciar y otra para parar. El 6 de diciembre de 2026 la Pi consultó el catálogo de OpenAI con su configuración y recibió HTTP 200 para `gpt-live-1.1`. Se verificaron el puerto USB configurado para la Pico, la entrada y salida Unitek en PipeWire y la disponibilidad de `pw-cat` en modo PCM. La apertura de una sesión y la conversación por audio son el siguiente ensayo.

- **Despliegue reversible.** Probar GPT-Live como módulo de voz independiente. La conversación por botón se controla desde Configuración y conserva la preferencia del usuario al terminar el ensayo. Mantener un solo lector del USB serie y reaccionar a una pulsación nueva de GP14. El protocolo actual ya comunica ese flanco. El LED de GP15 está ligado a la pulsación en el firmware actual.
- **Selector.** Si GPT-Live funciona bien en la prueba, añadir en Configuración una elección entre conversación por botón y GPT-Live. Guardar la elección de modo por separado de la preferencia de encendido.
- **Sesión.** Empezar con el [WebSocket primario de GPT-Live](https://developers.openai.com/api/docs/guides/voice-websockets), con audio PCM16 mono a 24 kHz. Esperar `session.started`, reproducir «Activado» por Piper en local y empezar a enviar el micrófono al acabar el aviso. La siguiente pulsación corta la captura y la cola de altavoz incluso durante una respuesta. Piper confirma «Desactivado» y la conexión termina con `session.close` y `session.closed`, con un plazo de espera acotado.
- **Personalidad y memoria.** Adaptar identidad, estado del robot y perfil al audio nativo. Usar el contexto de la sesión para seguir el hilo. Mantener la primera prueba sin delegación a un modelo de texto y sin escritura de turnos en la base habitual. Evaluar la recuperación selectiva de memoria entre sesiones tras comprobar la voz.
- **Validación.** Medir el tiempo desde la primera pulsación hasta «Activado», conversar varios turnos, interrumpir una respuesta y pulsar para parar mientras Lux habla. Comprobar si el micrófono recoge la voz del altavoz y probar la cancelación de eco de PipeWire si hace falta. Verificar el cierre y el regreso al modo de pulsación mantenida. La facturación activa incluye las pausas. [Coste de las sesiones de voz](https://developers.openai.com/api/docs/guides/voice-latency-cost)

## Personalidad y system prompt

La primera revisión del tono está desplegada. Lux recibe pautas de español hablado sin emojis, cercanía y respuestas acordes con sus capacidades. El prompt cubre «Luz» como transcripción del nombre y usa el perfil personal solo cuando aporta a la respuesta. El [ensayo de voz](experiments/conversation-tone.md) registra las primeras comprobaciones en la Pi.

Queda por probar cómo se siente el tono en turnos habituales con el botón, con el historial real, y decidir qué parte del lore entra en la identidad. El [modo de conversación](conversation-usage.md#editar-cómo-habla-lux) indica qué archivos editar y cómo recargar el servicio. Para el siguiente ajuste conserva los casos de saludo, charla casual, cambio de tema, pregunta sobre el perfil y petición de una acción pendiente de integrar.

## Incidencia de historia interrumpida y retomada

El usuario pidió una historia de longitud media. La voz se cortó antes del final. Horas después, al hacerle una pregunta casual sobre cómo estaba, Lux continuó la historia. Los dos hechos son observaciones del usuario. La causa sigue abierta.

Para reproducirla, distingue transcripción del segundo turno, historial enviado, texto devuelto, WAV generado y reproducción. El código actual usa topes de respuesta de **720 y 1200 tokens** con reintento por longitud, guarda el texto en SQLite antes de sintetizarlo, calcula plazos en Piper y PipeWire y reutiliza turnos previos para el contexto. `reintenta` recupera explícitamente una petición pendiente. Estos detalles permiten comprobar si se interrumpió la síntesis, la reproducción o la respuesta y si la continuación nació del contexto. Revisa solo el registro pertinente y trata voz y conversación como datos privados. Prueba también una petición explícita de continuar, para conservar ese comportamiento intencional.

## Hardware y funciones

| Asunto | Siguiente comprobación |
| --- | --- |
| Desplazamiento | Confirmar recepción de TT, ruedas, soportes y Cytron. Cotejar alimentación, presentar las dos plantas y probar un canal antes de montar cuatro motores. Después definir protocolo de control, parada al perder órdenes y conducción con GameSir. |
| Pan/tilt y seguimiento | Confirmar el material de la montura y los servos. Verificar centro, límites seguros y alimentación de cada eje sin la cámara cargada. Integrar giro manual y después seguimiento facial si se retoma. |
| Sensores | El [PIR HC-SR501](experiments/pir-hc-sr501.md) detectó gestos en banco. Queda por correlacionar disparos con una escena quieta y elegir qué sensores combinar en Lux. |
| Activación por voz | Aplazada tras retirar el ensayo. Si el usuario la recupera, validar activación por nombre, falsas activaciones y convivencia con audio. La conversación actual usa el botón. |
| Mensajes de voz | La implementación Windows y el reproductor están versionados. Confirmar envío físico desde la GUI con el micrófono y la salida elegidos cuando haga falta. |
| Reinstalación | Guías y scripts disponibles. Una reconstrucción limpia en otro equipo o tarjeta sigue siendo una validación independiente. |
