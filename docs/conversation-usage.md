# Lux Conversación

La Pi usa el micrófono y los altavoces de la tarjeta USB. Se puede hablar desde el panel con la Pico desconectada. Si se usa el pulsador físico, la Pico WH se conecta a lux.local por USB, el botón va de GP14 a GND y el LED verde va de GP15 a GND con su resistencia en serie.

El pulsador físico está desactivado en el firmware instalado. GP14 queda como entrada sin resistencia interna. Para volver a usarlo, cambia `BUTTON_ENABLED` a `True` en `pico/main.py` y vuelve a instalar el archivo en la Pico.

## En la Pi

**Configuración → Conversación** controla `lux-voice.service`. Los archivos `~/.config/lux-os/conversation-enabled` y `conversation-mode` guardan el encendido y el modo por separado. Sin ajustes guardados se usa `enabled` de `config.toml` y el modo de pulsación mantenida. Si la voz está apagada, cambiar el modo solo guarda la elección. Si está funcionando, cambiar el modo reinicia esa unidad y cierra cualquier turno abierto.

- Estado del servicio con `systemctl --user status lux-voice.service`.
- Preferencia guardada con `python3 main.py --conversation status`.
- Eventos de la prueba con `journalctl _SYSTEMD_USER_UNIT=lux-voice.service -n 40`.
- Para cambiar el modelo de pulsación mantenida, crea `~/.config/lux-conversacion/model` con el identificador de modelo.
- Ambos modos leen la clave de `~/.config/lux-conversacion/openai.key` al comenzar un turno o sesión. Usa un fichero accesible solo por el usuario de Lux.
- Los diálogos simulados se guardan en dialogo-pruebas.sqlite3. La memoria real utiliza dialogo.sqlite3.
- Para restaurar el programa anterior de la Pico, para el servicio y ejecuta deploy_pico.py con el puerto USB y --restore seguido de la copia que corresponda.

## Editar cómo habla Lux

El tono y la identidad viven en [identity.txt](../modules/conversation/identity.txt) y el estado del robot en [hardware.txt](../modules/conversation/hardware.txt). GPT-Live usa [live_identity.txt](../modules/conversation/live_identity.txt). Edita estos archivos en el repositorio de Windows y copia los cambios a `~/.local/share/lux-os/modules/conversation/` en la Pi. Si la conversación está activa, recarga los archivos con `systemctl --user try-restart lux-voice.service`. Si está apagada, se leerán la próxima vez que el usuario la encienda.

La Pi puede cargar un perfil personal desde `~/.config/lux-conversacion/profile.txt`. Este archivo UTF-8 es opcional, se guarda fuera del repositorio y tiene permisos `600`. La conversación normal puede usar sus datos cuando sean pertinentes. El modo pez conserva la identidad y el estado del robot y omite el perfil personal. Al editar el perfil, usa el mismo `try-restart` si la conversación está activa.

## Hablar

La tarjeta **Conversación** de la portada abre el control web. El panel usa el modo elegido en **Configuración**. En pulsación mantenida, espera a ver **Grabando** antes de hablar. En GPT-Live, **Iniciar conversación** y **Terminar conversación** abren y cierran una sesión. Si se pierde el contacto con la pestaña que inició la captura o sesión, la Pi cierra esa entrada.

Para un turno clásico más largo, pulsa **Hablar** y desliza hacia arriba antes de soltar, o selecciona **Grabar sin mantener**. Cuando acabes, usa **Enviar grabación** para pedir la respuesta o **Cancelar** para descartar el audio.

- **Pulsación mantenida.** Pulsa y espera a que se encienda el LED, habla y suelta para recibir la respuesta. En este modo Lux puede guardar recuerdos, abrir una nueva conversación o activar el modo pez.
- **GPT-Live 1.1.** Pulsa y suelta. Después de «Activado» puedes hablar varios turnos. Una segunda pulsación corta el micrófono y el audio de salida. Piper dice «Desactivado» al cerrar. GPT-Live mantiene el hilo durante esa sesión y usa el perfil local cuando existe. El historial SQLite pertenece al modo de pulsación mantenida.

En `[playback]` de `~/.config/lux-os/config.toml`, `live_volume` ajusta solo la voz de GPT-Live. Los avisos de Piper usan `volume`. Si falta `live_volume`, ambas pistas usan `volume`.
