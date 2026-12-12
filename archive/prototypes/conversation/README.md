# Lux Conversación

**Alcance.** Referencia histórica de Lux.
**Estado.** Archivado. Las rutas y órdenes originales pueden haber caducado.

El botón de la Pico WH va de GP14 a GND. El LED verde va de GP15 a GND con su resistencia en serie. La Pico se conecta a lux.local por USB y la Pi usa el micrófono y los altavoces de la tarjeta USB. El LED confirma que la Pi inició la grabación. Una pulsación durante el procesamiento o la reproducción se descarta, incluso si sigue presionada al terminar.

## En la Pi

El servicio de usuario lux-conversacion ejecuta lux.py con Python y pyserial. Reutiliza Whisper base, Piper y PipeWire. El programa de la Pico usa MicroPython. El instalador deploy_pico.py copia el main.py anterior a ~/.local/share/lux-conversacion/backups antes de verificar e instalar el nuevo.

- Estado del servicio con systemctl --user status lux-conversacion.
- Eventos de la prueba con journalctl _SYSTEMD_USER_UNIT=lux-conversacion.service -n 40.
- Para cambiar el modelo, crea ~/.config/lux-conversacion/model con el identificador de modelo.
- Lee la clave desde ~/.config/lux-conversacion/openai.key. Usa un fichero accesible solo por el usuario de Lux. El servicio relee la clave en cada turno.
- Los diálogos simulados se guardan en dialogo-pruebas.sqlite3. La memoria real utiliza dialogo.sqlite3.
- Para restaurar el programa anterior de la Pico, para el servicio y ejecuta deploy_pico.py con el puerto USB y --restore seguido de la copia que corresponda.

## Hablar

Pulsa y espera a que se encienda el LED antes de hablar. Suelta y espera la respuesta. Como comandos, prueba «recuerda que mi color es verde», «qué recuerdas de mi color», «corrige mi color a azul», «olvida mi color», «nueva conversación», «activa el modo pez» o «sal del modo pez».
