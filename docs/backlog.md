# Trabajo pendiente

## Siguiente chat de voz · personalidad y system prompt

Lux es un personaje y un compañero con historia propia. El usuario quiere trabajar el lore y cómo habla en un chat dedicado. El robot debe saber qué capacidades tiene, responder al contenido de la pregunta y atribuirse únicamente acciones que su software realiza. Si propone algo que requiere que el usuario o Codex actúe, debe decirlo como propuesta. El nombre es **Lux**, aunque Whisper escriba a veces «Luz». Evita que una transcripción aproximada convierta un saludo normal en una corrección repetitiva.

Punto de entrada en `modules/conversation/identity.txt`, `hardware.txt` y `dialogue.py`. Los dos textos se leen al iniciar `Dialogue` y forman parte de las instrucciones junto a hechos, fragmentos e historial. `hardware.txt` conserva una descripción anterior que todavía dice que la tracción sigue sin decidirse. La versión que se proponga debe reflejar las capacidades desplegadas y las compras confirmadas, con el nivel de detalle útil para hablar.

Casos para comprobar con respuestas de texto antes de desplegar voz. Saludo «¿sigues ahí, Lux?», charla casual, conversación sobre el lore, sugerencia sobre el proyecto y petición de conducir o accionar un servo aún sin implementar. Después de un cambio de texto, verificar qué archivos están desplegados y probar un turno completo con el botón y la voz de Piper. El chat dedicado decide qué parte del lore entra en la identidad.

## Incidencia de historia interrumpida y retomada

El usuario pidió una historia de longitud media. La voz se cortó antes del final. Horas después, al hacerle una pregunta casual sobre cómo estaba, Lux continuó la historia. Los dos hechos son observaciones del usuario. La causa sigue abierta.

Para reproducirla, distingue transcripción del segundo turno, historial enviado, texto devuelto, WAV generado y reproducción. El código actual usa topes de respuesta de **720 y 1200 tokens** con reintento por longitud, guarda el texto en SQLite antes de sintetizarlo, calcula plazos en Piper y PipeWire y reutiliza turnos previos para el contexto. `reintenta` recupera explícitamente una petición pendiente. Estos detalles permiten comprobar si se interrumpió la síntesis, la reproducción o la respuesta y si la continuación nació del contexto. Revisa solo el registro pertinente y trata voz y conversación como datos privados. Prueba también una petición explícita de continuar, para conservar ese comportamiento intencional.

## Hardware y funciones

| Asunto | Siguiente comprobación |
| --- | --- |
| Desplazamiento | Confirmar recepción de TT, ruedas, soportes y Cytron. Cotejar alimentación, presentar las dos plantas y probar un canal antes de montar cuatro motores. Después definir protocolo de control, parada al perder órdenes y conducción con GameSir. |
| Pan/tilt y seguimiento | Confirmar el material de la montura y los servos. Verificar centro, límites seguros y alimentación de cada eje sin la cámara cargada. Integrar giro manual y después seguimiento facial si se retoma. |
| Sensores | El [PIR HC-SR501](experiments.md#pir-de-movimiento--hc-sr501) detectó gestos en banco. Queda por correlacionar disparos con una escena quieta y elegir qué sensores combinar en Lux. |
| Activación por voz | Aplazada tras retirar el ensayo. Si el usuario la recupera, validar activación por nombre, falsas activaciones y convivencia con audio. La conversación actual usa el botón. |
| Mensajes de voz | La implementación Windows y el reproductor están versionados. Confirmar envío físico desde la GUI con el micrófono y la salida elegidos cuando haga falta. |
| Reinstalación | Guías y scripts disponibles. Una reconstrucción limpia en otro equipo o tarjeta sigue siendo una validación independiente. |
