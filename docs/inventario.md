# Inventario inicial de Lux

Inventario levantado desde Windows y la Pi 5. El repositorio conserva el punto de partida antes de reorganizar el programa que ya está instalado en las placas.

## Qué está en marcha

| Equipo | Programa | Función y forma de arrancar |
| --- | --- | --- |
| Pi 5, `lux.local` | `lux-conversacion.service` | Un único servicio de Lux, activo y habilitado. systemd arranca `~/.local/share/lux-conversacion/app/lux.py` mediante el Python del sistema y pasa el puerto USB de la Pico. |
| Pi 5 | `lux.py` y `dialogo.py` | El primero coordina botón, ALSA, Whisper, Piper y reproducción. El segundo se importa en el mismo proceso y gestiona el diálogo, OpenAI y la memoria SQLite. |
| Pi 5 | `arecord`, Whisper, Piper y `pw-play` | Programas que Lux lanza durante un turno. La grabación empieza al pulsar y el procesamiento al soltar. PipeWire es el servicio de audio del sistema. |
| Pico WH | `main.py` de MicroPython | Arranca al encender la placa. Lee el botón en GP14 y recibe de la Pi la orden de encender el LED en GP15. Envía el estado del botón por USB. La fuente del firmware se llama `pico/pico_main.py` en este repositorio. |

La Pi confirmó un turno completo en el arranque actual y tiene abierto el USB de la Pico. Los archivos de la instalación de conversación y la unidad de systemd se cotejaron por SHA-256 con los originales de Windows. El instalador verificó `main.py` en la Pico al cargarlo. Para este inventario se verificó la comunicación en directo sin interrumpir el servicio para volver a leer el archivo de la placa.

## Herramientas, pruebas y proyectos anteriores

| Fuente | Estado |
| --- | --- |
| `tests/verificar.py` | Pruebas de regresión. La unidad de systemd no las ejecuta. |
| `pico/deploy_pico.py` | Instalador puntual de la Pico. Guarda una copia de su `main.py` anterior y verifica el nuevo firmware antes de reiniciar la placa. |
| `experimentos/lux-voz/` | Fuente de la app de Rust para Windows. Su orden SSH llama a `~/.local/bin/lux-dice` en la Pi. Se conserva también ese script, invocado bajo demanda y sin su propio servicio. |
| `experimentos/dht11/` | Dashboard Astro/React, servidor y firmware anterior del sensor. La Pico de Lux está sirviendo el protocolo del botón en esta instalación. El dashboard necesita su propio arranque en el PC. |
| Activación por voz | El ensayo manos libres se retiró. La Pi arranca el servicio del pulsador. |
| Cámara, servos y tracción | Hubo pruebas independientes y planificación. El servicio actual coordina voz y pulsador. No hay un módulo de tracción ni de seguimiento facial desplegado en Lux. |

La Pi conserva una copia anterior del firmware en `~/.local/share/lux-conversacion/backups/`. Las conversaciones y recuerdos viven en SQLite en el directorio de datos de esa misma instalación. La clave y la selección del modelo se leen de `~/.config/lux-conversacion/`. Cada robot tendrá su propia configuración y datos.

## Consultar la instalación de la Pi

```sh
systemctl --user status lux-conversacion.service
systemctl --user cat lux-conversacion.service
journalctl _SYSTEMD_USER_UNIT=lux-conversacion.service -b -n 40 --no-pager
ls -l /dev/serial/by-id/
ls -l ~/.local/share/lux-conversacion/app/
```

## Preparar una segunda unidad

La instalación actual usa Python 3 con pyserial 3.5, ALSA y PipeWire. Whisper.cpp v1.9.6 y el modelo multilingüe `ggml-base.bin` están en `~/.local/share/lux-stt/`. Piper 1.9.0 vive en `~/.local/share/lux-tts/venv/`, con la voz `es_ES-sharvard-medium` y su JSON en `~/.local/share/lux-tts/voices/`. La Pico necesita MicroPython. El firmware, el repositorio y los archivos descargables de los modelos son piezas distintas de la instalación.

La siguiente fase es introducir un `pi5/main.py` que arranque los módulos de Lux y mantener un `main.py` propio en la Pico para GPIO. Ambos intérpretes ejecutan en equipos distintos y se comunican por USB. Para poder reproducir el conjunto, falta parametrizar el USB y la tarjeta de sonido para cada unidad, preparar el instalador de dependencias y verificar una instalación desde cero. El fichero de systemd de esta primera versión conserva el identificador USB de la Pico actual.
