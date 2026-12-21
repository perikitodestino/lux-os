# Trabajo pendiente

**Alcance.** Preguntas abiertas, incidencias y funciones aplazadas.
**Estado.** Pendientes, sin autorización automática de ejecución.

## Latencia de conversación clásica

[Plan por fases](../luxos/conversation-latency.md). La [batería del 20/12](../luxos/conversation-latency.md#pruebas-de-conversación--20-de-diciembre) cubrió entradas cortas, medias y largas en condiciones controladas. Las [cuatro tomas de micro](../experiments/usb-audio-piper.md#tomas-recuperadas-del-20122026) no mostraron recorte. Queda medir conversación espontánea, comparar transcripciones y aislar la recuperación del AGC. Antes de atribuir cortes a un modelo, separar [captura, ganancia y AGC](../experiments/usb-audio-piper.md#captura-ganancia-y-agc), pausa, STT, generación y reproducción. La [invocación](../luxos/voice-activation.md#comportamiento-vigente) y el seguimiento tienen ajustes distintos.

## Gestos y seguimiento autónomo

El usuario dejó en pausa el trabajo de visión para decidir qué gestos le resultarían útiles. El [seguimiento facial](../experiments/usb-face-tracking.md) y el [contador de peinetas](../experiments/usb-hand-gestures.md) están desplegados.

- **Seguimiento.** Verificar desplazamiento y readquisición con el usuario moviéndose ante la Brio.
- **Doble peineta.** Al retomar, comprobar la detección por mano. La propuesta es confirmar y rearmar cada mano por separado. Dos gestos simultáneos podrían sumar dos y generar una sola reacción.
- **Reacciones a gestos.** Quedó como propuesta un registro que asigne una reacción a cada gesto confirmado. Las acciones fijas se resolverían en la Pi. Las reacciones conversacionales enviarían a Luna un evento de texto por gesto, con respuesta visible en el panel y la opción de reproducirla por Piper.
- **Seguir al usuario de forma autónoma.** Es una fase futura que el usuario pedirá cuando quiera retomarla. Incluye reconocer a la persona objetivo con la cámara y mover a Lux para seguirla. El recuadro y el desvío del seguimiento facial actual sirven como punto de partida.

## GPT-Live 1.1 · Legacy

GPT-Live 1.1 queda disponible en Configuración como Legacy. Retomar su evaluación si el usuario vuelve a elegirlo. El encendido y el modo tienen preferencias separadas. La Pi abrió y cerró una sesión real con audio sintético. El [ensayo](../experiments/gpt-live-voice.md) recoge la comprobación y el [modo de conversación](../luxos/conversation-usage.md) describe el botón y la memoria disponible.

El usuario ya confirmó apertura, conversación y cierre con el botón y el sonido del montaje habitual. Queda valorar el nuevo volumen, el eco acústico y la interrupción durante una respuesta. La recuperación de memoria entre sesiones se puede evaluar después. La facturación activa incluye las pausas. [Coste de las sesiones de voz](https://developers.openai.com/api/docs/guides/voice-latency-cost)

## Personalidad y system prompt

La primera revisión del tono está desplegada. Lux recibe pautas de español hablado sin emojis, cercanía y respuestas acordes con sus capacidades. El prompt cubre «Luz» como transcripción del nombre y usa el perfil personal solo cuando aporta a la respuesta. El [ensayo de voz](../experiments/conversation-tone.md) registra las primeras comprobaciones en la Pi.

Queda valorar el tono con el micrófono real y el historial habitual, y decidir qué parte del lore y del perfil personal incorporar. El [modo de conversación](../luxos/conversation-usage.md#editar-cómo-habla-lux) indica qué archivos editar y cómo recargar el servicio. Para el siguiente ajuste conserva los casos de saludo, charla casual, cambio de tema, pregunta sobre el perfil y petición de una acción pendiente de integrar.

## Incidencia de historia interrumpida y retomada

El usuario pidió una historia de longitud media. La voz se cortó antes del final. Horas después, al hacerle una pregunta casual sobre cómo estaba, Lux continuó la historia. Los dos hechos son observaciones del usuario. La causa sigue abierta.

Para reproducirla, distinguir STT, contexto enviado, texto generado, síntesis y reproducción. El [seguimiento de la auditoría](../luxos/conversation-audit-2026-12-19.md#seguimiento-de-correcciones--19-de-diciembre) recoge las correcciones y pruebas de recuperación. Sigue pendiente reproducir la historia original y el cambio posterior de tema con habla real. Probar también una petición explícita de continuar.

## Hardware y funciones

| Asunto | Siguiente comprobación |
| --- | --- |
| Stick | Valorar en suelo los [cuatro sectores](../experiments/stick-sectors.md) instalados y la tolerancia de 7°. Medir parada ante pérdida del mando y verificar el rearme con tracción. |
| Independencia del PC | Confirmar primero la alimentación de la Pico 2 W y después medir autonomía con el [POCO por OTG](../hardware/power.md) y comprobar el nuevo ajuste de potencia por USB cuando la Pico 2 W esté en la Pi. |
| Tracción y mecánica | Seguir la [guía de tracción](../hardware/drivetrain.md). Medir latencia de parada y desvío. Registrar por separado el deslizamiento ocasional de la goma. Confirmar recepción de soportes y Yahboom en [Compras](../hardware/purchases.md#pedidos-y-montaje). El [segundo Cytron](decisions/002-dual-cytron.md) está en reserva. El montaje de cuatro canales queda aplazado. |
| Pan/tilt y seguimiento | El servo averiado se descartó y el paso a paso queda en banco. Confirmar el material de la montura y los servos. Verificar centro, límites seguros y alimentación de cada eje sin la cámara cargada. Integrar giro manual y después seguimiento facial si se retoma. |
| Sensores | El [PIR HC-SR501](../experiments/pir-hc-sr501.md) detectó gestos en banco. Queda por correlacionar disparos con una escena quieta y elegir qué sensores combinar en Lux. |
| IMU para el chasis | La [MPU-6500](../experiments/imu-mpu6050.md) detectó semivueltas manuales, pausas y cambios de sentido. Se quiere evaluar la corrección de deriva desde la Pico. Al montar el chasis, comprobar el ángulo con marcas, la deriva en reposo y la vibración de los motores. Valorar un magnetómetro si se necesita rumbo absoluto. |
| Activación por voz | Disponibles la invocación por nombre, la respuesta única, el seguimiento configurable y la entrada manual. Queda validar falsas activaciones, habla real y convivencia con audio. [Comportamiento y evidencia](../luxos/voice-activation.md). |
| Mensajes de voz | La implementación Windows y el reproductor están versionados. Confirmar envío físico desde la GUI con el micrófono y la salida elegidos cuando haga falta. |
| Posible migración de almacenamiento | Depende del presupuesto y de comprar otra microSD. Si José Antonio decide hacerlo, reconstruir y validar todos los servicios, recursos de voz y datos del personaje en la tarjeta nueva. Conservar la tarjeta actual intacta. [Guía de recuperación](../installation/recovery.md). |
