# Arquitectura de Lux OS

`main.py` lee la configuración y carga solo los módulos elegidos. Con `python3 main.py` arranca los marcados con `enabled = true`. `--module NAME` permite elegir uno o varios para una sesión concreta y `--list` muestra la configuración sin importar los módulos ni abrir dispositivos.

Los servicios implementan una función `run(settings, config, stop)`. Reciben su sección del TOML, la configuración completa para los ajustes compartidos y un evento que indica cuándo cerrar. Arrancan en el mismo proceso en hilos independientes, así pueden convivir la conversación, los sensores y el servidor web. El supervisor pide el cierre del conjunto si un módulo activo falla y deja que systemd lo reinicie.

## Agregar una función

1. Pon su implementación en `modules/<name>/`. Añade subcarpetas si agrupan un dispositivo, como `modules/sensors/camera/`.
2. Si el módulo debe quedar escuchando o sirviendo peticiones, crea una función `run(settings, config, stop)`. Regístrala bajo `[modules.<name>]` con `entrypoint = "modules.<name>.<file>:run"` y elige `enabled`.
3. Las operaciones que se ejecutan bajo demanda se importan desde el módulo que las necesita. Hoy la conversación usa el módulo de escucha y el de reproducción. También se puede llamar a reproducción desde `main.py --say` o `--play` sin iniciar conversación.

`lux-os.service` ejecuta el lanzador con `--exclude-module conversation`. La conversación por botón tiene su propia unidad, `lux-voice.service`, y su arranque depende de la preferencia de Configuración. El [panel Astro](../modules/web/README.md) se sirve con Node.js en `lux-web.service`. Si añadimos sensores o motores de la Pico, habrá que compartir el enlace USB con el pulsador a través de un único lector, porque el puerto serie se abre en exclusiva.

La Pi y la Pico tienen puntos de entrada propios. `pico/main.py` arranca en MicroPython y maneja el pulsador y el LED. `main.py` arranca en Linux y se ocupa de la aplicación.

El panel envía las órdenes de conversación a `lux-voice.service` a través de un socket Unix privado en `$XDG_RUNTIME_DIR/lux-voice/control.sock`. La entrada web y el lector opcional de la Pico comparten el controlador de voz. Una sola entrada puede controlar el turno activo y se cierra la captura o sesión web si la pestaña deja de renovar su control.
