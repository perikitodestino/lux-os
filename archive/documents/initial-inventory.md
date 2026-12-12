# Inventario inicial de Lux

**Alcance.** Referencia histórica de Lux.
**Estado.** Archivado. Las rutas y órdenes originales pueden haber caducado.

Inventario histórico de la instalación antes de migrar al lanzador modular. Consulta el [estado actual](../../docs/project/current-state.md) para saber qué se ejecuta hoy y [recuperación](../../docs/installation/recovery.md) para reinstalar.

## Qué estaba en marcha antes de la migración

| Equipo | Programa | Función y forma de arrancar |
| --- | --- | --- |
| Pi 5, `lux.local` | `lux-conversacion.service` | Un único servicio de Lux, activo y habilitado. systemd arranca `~/.local/share/lux-conversacion/app/lux.py` mediante el Python del sistema y pasa el puerto USB de la Pico. |
| Pi 5 | `lux.py` y `dialogo.py` | El primero coordina botón, ALSA, Whisper, Piper y reproducción. El segundo se importa en el mismo proceso y gestiona el diálogo, OpenAI y la memoria SQLite. |
| Pi 5 | `arecord`, Whisper, Piper y `pw-play` | Programas que Lux lanza durante un turno. La grabación empieza al pulsar y el procesamiento al soltar. PipeWire es el servicio de audio del sistema. |
| Pico WH | `main.py` de MicroPython | Arranca al encender la placa. Lee el botón en GP14 y recibe de la Pi la orden de encender el LED en GP15. Envía el estado del botón por USB. La fuente del firmware está en `pico/main.py`. |

La Pi confirmó un turno completo en el arranque actual y tiene abierto el USB de la Pico. Los archivos de la instalación de conversación y la unidad de systemd se cotejaron por SHA-256 con los originales de Windows. El instalador verificó `main.py` en la Pico al cargarlo. Para este inventario se verificó la comunicación en directo sin interrumpir el servicio para volver a leer el archivo de la placa.

## Herramientas y pruebas

| Fuente | Estado |
| --- | --- |
| `tests/` | Pruebas de regresión. La unidad de systemd no las ejecuta. |
| `pico/deploy_pico.py` | Instalador puntual de la Pico. Guarda una copia de su `main.py` anterior y verifica el nuevo firmware antes de reiniciar la placa. |
| [Registro de experimentos](../../docs/experiments/README.md) | Prototipos de escritorio y DHT11, ensayos de activación por voz, cámara y servos. |

La Pi conserva una copia anterior del firmware en `~/.local/share/lux-conversacion/backups/`. Las conversaciones y recuerdos viven en SQLite en el directorio de datos de esa misma instalación. La clave y la selección del modelo se leen de `~/.config/lux-conversacion/`. Cada robot tendrá su propia configuración y datos.

## Consultar la instalación de la Pi

```sh
systemctl --user status lux-conversacion.service
systemctl --user cat lux-conversacion.service
journalctl _SYSTEMD_USER_UNIT=lux-conversacion.service -b -n 40 --no-pager
ls -l /dev/serial/by-id/
ls -l ~/.local/share/lux-conversacion/app/
```
