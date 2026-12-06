# Lux Conversación

El botón de la Pico WH va de GP14 a GND. El LED verde va de GP15 a GND con su resistencia en serie. La Pico se conecta a lux.local por USB y la Pi usa el micrófono y los altavoces de la tarjeta USB. El LED confirma que la Pi inició la grabación. Una pulsación durante el procesamiento o la reproducción se descarta, incluso si sigue presionada al terminar.

## En la Pi

El servicio de usuario `lux-os.service` ejecuta `main.py` con Python. El lanzador carga la conversación si está activada en `~/.config/lux-os/config.toml`. La conversación usa pyserial y los módulos de grabación, Whisper y reproducción con Piper y PipeWire. La Pico usa MicroPython. El instalador `pico/deploy_pico.py` copia su `main.py` anterior a `~/.local/share/lux-conversacion/backups` antes de instalar el nuevo.

- Estado del servicio con `systemctl --user status lux-os.service`.
- Eventos de la prueba con `journalctl _SYSTEMD_USER_UNIT=lux-os.service -n 40`.
- Para cambiar el modelo, crea ~/.config/lux-conversacion/model con el identificador de modelo.
- Lee la clave desde ~/.config/lux-conversacion/openai.key. Usa un fichero accesible solo por el usuario de Lux. El servicio relee la clave en cada turno.
- Los diálogos simulados se guardan en dialogo-pruebas.sqlite3. La memoria real utiliza dialogo.sqlite3.
- Para restaurar el programa anterior de la Pico, para el servicio y ejecuta deploy_pico.py con el puerto USB y --restore seguido de la copia que corresponda.

## Editar cómo habla Lux

El tono y la identidad viven en [identity.txt](../modules/conversation/identity.txt) y el estado del robot en [hardware.txt](../modules/conversation/hardware.txt). Edita estos archivos en el repositorio de Windows y copia los cambios a `~/.local/share/lux-os/modules/conversation/` en la Pi. Reinicia `lux-os.service` con `systemctl --user restart lux-os.service` para que se lean en el siguiente turno.

La Pi puede cargar un perfil personal desde `~/.config/lux-conversacion/profile.txt`. Este archivo UTF-8 es opcional, se guarda fuera del repositorio y tiene permisos `600`. La conversación normal puede usar sus datos cuando sean pertinentes. El modo pez conserva la identidad y el estado del robot y omite el perfil personal. Reinicia el mismo servicio si editas el perfil.

## Hablar

Pulsa y espera a que se encienda el LED antes de hablar. Suelta y espera la respuesta. Como comandos, prueba «recuerda que mi color es verde», «qué recuerdas de mi color», «corrige mi color a azul», «olvida mi color», «nueva conversación», «activa el modo pez» o «sal del modo pez».
