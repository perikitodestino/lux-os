# GPT-Live 1.1

**Alcance.** Voz a voz en la Pi 5 mediante WebSocket, con audio PCM mono a 24 kHz y control de sesión en GP14.

**Estado.** Sesión de OpenAI verificada con audio sintético. El panel guarda GPT-Live como modo con la voz apagada. Sigue pendiente el ensayo con micrófono, altavoces y botón real.

## Registro

El 6 de diciembre de 2026 se generó una pregunta con Piper y se convirtió a PCM16 mono de 24 kHz con FFmpeg. Desde la Pi se abrió `gpt-live-1.1`, se recibió `session.started`, se envió el audio en fragmentos y se recibió audio con la transcripción «Sí, aquí estoy». OpenAI respondió `session.closed` al cierre. El ensayo no abrió la entrada USB ni reprodujo el audio por los altavoces de Lux.

El [módulo Live](../../modules/conversation/live.py) comparte el lector USB con la pulsación mantenida. El [servicio de voz](../../deploy/lux-voice.service) ejecuta un solo modo según Configuración. Las pruebas del botón simulan la pulsación, la suelta, la segunda pulsación y la desconexión. En Playwright se eligió GPT-Live y se recargó el panel para comprobar que la elección persistía con la voz apagada.

En la prueba física, espera el aviso «Activado», conversa e interrumpe una respuesta. Pulsa de nuevo mientras Lux habla y comprueba que se corta la voz y suena «Desactivado». Si la salida se cuela en la entrada USB, revisa el eco acústico entre el micro y los altavoces.
