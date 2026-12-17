# Recuperar Lux tras un formateo

**Alcance.** Orden de instalación y datos externos al repositorio.
**Estado.** Despliegue incremental verificado. Reinstalación limpia todavía pendiente.

1. Preparar copias privadas y comprobar que se abren. La microSD y la flash de la Pico son independientes.
2. [Sistema base y dependencias de Pi 5](pi5.md). Restaurar configuración y datos privados, o crear configuración nueva con la voz apagada.
3. [Herramientas web](web-environment.md) y, para visión, los entornos y modelos de [cara](../experiments/usb-face-tracking.md) y [mano](../experiments/usb-hand-gestures.md).
4. [Identificar la Pico](pico.md). Conservar su firmware si coincide. Configurar el puerto antes de habilitar el lector.
5. [Preparar la instalación y las unidades](services.md). Verificar panel, movimiento y preferencias. Las pruebas físicas y la activación de voz dependen del usuario.

## Software de referencia

La instalación de Lux se comprobó en Raspberry Pi OS de 64 bits, basado en Debian 13, con Python 3.13.5 y pyserial 3.5. La captura usa ALSA (`arecord`), la reproducción usa PipeWire (`pw-play`) y WirePlumber, y el arranque usa systemd de usuario. SQLite y FTS5 se usan desde Python. La cámara ya se probó con `rpicam-apps` y el equipo también tiene FFmpeg. Son herramientas independientes que puedes recuperar si vas a hacer esas pruebas.

El repositorio contiene el código de Lux y el instalador de dependencias. El instalador recupera **Whisper.cpp v1.9.6**, el modelo multilingüe **ggml-base**, **Piper 1.9.0** con su entorno Python y la voz **es_ES-sharvard-medium**. Fija el código de Whisper y la revisión de la voz, y comprueba por SHA-256 el modelo de Whisper, la voz y su JSON. Conserva las rutas que usaba Lux antes de la reorganización.

Para recuperar las herramientas de Astro y React en esta misma Pi, consulta el [entorno web](web-environment.md). La conversación no depende de Node.js.

| Componente | Ruta en la Pi |
| --- | --- |
| Música de prueba | `~/.local/share/lux-media/test.mp3` fuera de Git. [Descarga y requisitos](../../luxos/web/README.md#speaker-test). |
| Código de Lux OS | `~/.local/share/lux-os/` |
| Configuración de módulos | `~/.config/lux-os/config.toml` |
| Whisper | `~/.local/share/lux-stt/whisper.cpp` y `models/ggml-base.bin` dentro de `lux-stt` |
| Piper | `~/.local/share/lux-tts/venv` y `voices/` dentro de `lux-tts` |
| Entorno del servicio de voz | `~/.local/share/lux-os/voice-env`, creado por `deploy/pi5/install-dependencies.sh` con `websockets` fijado en `deploy/pi5/voice-requirements.txt` |
| Clave y selección opcional de modelo | `~/.config/lux-conversacion/openai.key` y `model` |
| Diálogo y recuerdos | `~/.local/share/lux-conversacion/dialogo.sqlite3` |

## Antes de formatear

Desde Windows, sigue [la guía de la carpeta del personaje](../../character/README.md) para copiar y verificar el diálogo, los recuerdos, el perfil, las preferencias y el código desplegado. El respaldo usa la API de copia de SQLite mientras Lux funciona. Su archivo privado queda en `D:\Lux\character\private\snapshots\`. Coteja la fecha y verifica la copia local antes de sustituir la microSD.

Para una reinstalación de todo el robot, conserva también los demás ajustes de `~/.config/lux-os/` que pertenezcan a otros módulos. Si quieres arrancar con memoria limpia, Lux crea la base al iniciar conversación.



Guarda también la configuración Wi-Fi privada de la Pico cuando corresponda. Un git clone recupera código y documentación, no los datos personales del robot. Los pesos de visión y de voz se recuperan con sus versiones y hashes. [Fuentes de Whisper](https://github.com/ggml-org/whisper.cpp/tree/96ec4d9823e9d0211944172da35f9f29134af990) · [Piper](https://pypi.org/project/piper-tts/1.9.0/) · [Voz](https://huggingface.co/rhasspy/piper-voices/tree/0e65c26a78e9a841beb05f417d0240aca74d38cb/es/es_ES/sharvard/medium).
