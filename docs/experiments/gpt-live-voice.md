# GPT-Live 1.1

**Alcance.** Voz a voz en la Pi 5 mediante WebSocket, con audio PCM mono a 24 kHz y control histórico en GP14 y control actual en el panel.

**Estado.** El usuario confirmó apertura, conversación y cierre con el montaje habitual. La salida de GPT-Live se ajustó después de que el usuario la oyera más baja que los avisos locales.

## Registro

El 6 de diciembre de 2026 se generó una pregunta con Piper y se convirtió a PCM16 mono de 24 kHz con FFmpeg. Desde la Pi se abrió `gpt-live-1.1`, se recibió `session.started`, se envió el audio en fragmentos y se recibió audio con la transcripción «Sí, aquí estoy». OpenAI respondió `session.closed` al cierre. El ensayo no abrió la entrada USB ni reprodujo el audio por los altavoces de Lux.

El [módulo Live](../../luxos/pi5/modules/conversation/live.py) compartía el lector USB con la pulsación mantenida durante este ensayo. Hoy recibe órdenes del panel web. El [servicio de voz](../../deploy/pi5/lux-voice.service) ejecuta un solo modo según Configuración. Las pruebas del botón simulan la pulsación, la suelta, la segunda pulsación y la desconexión. En Playwright se eligió GPT-Live y se recargó el panel para comprobar que la elección persistía con la voz apagada.

Con el botón, el micro y los altavoces reales, el usuario confirmó que podía iniciar y cerrar la sesión y conversar varios turnos. Percibió la respuesta como inmediata y la voz del modelo más baja que los avisos de Piper. El ajuste de la pista del modelo pasó de `0.60` a `0.75`, y se comprobó con una prueba de regresión que ambos avisos siguen usando `0.60`. Queda valorar el nuevo nivel al oído y probar el corte durante una respuesta.


En el modo actual el panel abre o cierra la sesión. El usuario también validó GPT-Live desde el navegador. El módulo usa /v1/live/sessions, session.start y session.started para la apertura, session.close y session.closed para terminar. PipeWire admite PCM con pw-cat. La presencia del módulo de cancelación de eco no acredita cancelación efectiva en el montaje. Pendiente comprobar acústica con los altavoces reales.
