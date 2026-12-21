# Arquitectura de LuxOS

**Alcance.** Procesos, propiedad de recursos y puntos de entrada.
**Estado.** Tres destinos de código, cuatro unidades de usuario en Linux.

| Proceso | Ejecuta | Responsabilidad |
| --- | --- | --- |
| lux-os | [main.py](../../luxos/pi5/main.py) con --exclude-module conversation | Módulos Python configurados. Sale con éxito si no queda ninguno. |
| lux-voice | El mismo lanzador con --module conversation | Micrófono y salida de voz según preferencia. LUX_PICO_RC=1 excluye la entrada serie. |
| lux-drive | [read_drive.py](../../luxos/pi5/modules/movement/read_drive.py) | Prioriza USB de datos emparejado, del que es lector exclusivo. Si falta, consulta la Pico por Wi-Fi emparejado. Publica el último estado por sustitución atómica de JSON. |
| lux-web | [Panel Node](../../luxos/web/README.md) | Astro SSR, interfaz React/TSX, API, captura compartida y procesos de visión a demanda. |
| Pico 2 W | [main.py MicroPython](../../luxos/pico/main.py) | BLE, mezcla de movimiento y telemetría independientes de Linux. |

## Módulos de la Pi

Para las rutas de la Pi consulta [distribución](../architecture/pi5-layout.md) y [ajustes](../architecture/configuration.md). La activación de conversación depende de la preferencia del usuario.

Desde `luxos/pi5/`, `main.py` lee la configuración y carga solo los módulos elegidos. Con `python3 main.py` arranca los marcados con `enabled = true`. `--module NAME` permite elegir uno o varios para una sesión concreta y `--list` muestra la configuración sin importar los módulos ni abrir dispositivos.

Los servicios implementan una función `run(settings, config, stop)`. Reciben su sección del TOML, la configuración completa para los ajustes compartidos y un evento que indica cuándo cerrar. Arrancan en el mismo proceso en hilos independientes, así pueden convivir varios módulos del mismo lanzador. El supervisor pide el cierre del conjunto si un módulo activo falla y deja que systemd lo reinicie.

## Agregar una función

1. Pon su implementación en `modules/<name>/`. Añade subcarpetas si agrupan un dispositivo, como `modules/vision/`.
2. Si el módulo debe quedar escuchando o sirviendo peticiones, crea una función `run(settings, config, stop)`. Regístrala bajo `[modules.<name>]` con `entrypoint = "modules.<name>.<file>:run"` y elige `enabled`.
3. Las operaciones que se ejecutan bajo demanda se importan desde el módulo que las necesita. Hoy la conversación usa el módulo de escucha y el de reproducción. También se puede llamar a reproducción desde `main.py --say` o `--play` sin iniciar conversación.

El módulo [sensors](../../luxos/pi5/modules/sensors/README.md) procesa las muestras del banco en la Pi. El panel consulta su contador y cambia los ajustes mediante el socket privado `lux-claps.sock`.

## Comunicación

El panel envía las órdenes de conversación a `lux-voice.service` a través de un socket Unix privado en `$XDG_RUNTIME_DIR/lux-voice/control.sock`. El controlador conserva compatibilidad con el pulsador histórico, excluido del servicio de voz instalado. Una sola entrada puede controlar el turno activo y se cierra la captura o sesión web si la pestaña deja de renovar su control.


El [protocolo de movimiento](protocols/drive.md) usa un canal separado. El panel localiza el lanzador en ../pi5/main.py y los detectores en ../pi5/modules/vision desde web/. El streaming entrega JPEG con prefijo de longitud de cuatro bytes big-endian a los detectores. Una captura alimenta vídeo, foto, cara y manos para evitar que varios procesos disputen la cámara.
