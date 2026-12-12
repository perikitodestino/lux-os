# Panel web de LuxOS

**Alcance.** Panel Astro, React y TypeScript de la Pi 5.
**Estado.** Aplicación Node independiente, desplegada en el puerto 4321.

Panel local de Lux en Astro con React y TypeScript. La portada tiene seis tarjetas. En **Cámara** se puede elegir CSI o USB, descargar un JPEG del directo y activar el seguimiento facial y los gestos en USB. Consulta la preparación de [OpenCV y YuNet](../../docs/experiments/usb-face-tracking.md) y [MediaPipe](../../docs/experiments/usb-hand-gestures.md) para restaurar la detección en otra instalación.

La vista inicia la cámara a demanda, comparte una captura por fuente entre las pestañas abiertas y libera el sensor al cerrar la última vista. El vídeo se sirve como MJPEG a 15 FPS. CSI usa `rpicam-vid` a 640 × 480 y USB usa FFmpeg a 1280 × 720. La descarga de fotos se guarda en el navegador.

La portada consulta `/api/status` cada tres segundos. Cuando la Pi enumera la cámara CSI, el panel comprueba que entregue un fotograma antes de habilitar la tarjeta. La comprobación reutiliza el directo si ya está abierto y, en reposo, conserva el resultado durante quince segundos. El estado de la Pico indica si aparece por USB y el de conversación si su servicio está activo. El audio distingue los puertos de captura y reproducción de la tarjeta ALSA `Device` (configurable con `LUX_AUDIO_CARD`). El estado de los jacks solo se puede mostrar cuando PipeWire lo conoce. El adaptador Unitek de Lux expone la entrada y la salida, pero informa disponibilidad desconocida en ambos jacks.

La sección Audio ajusta el volumen de salida (0–100 %) y el silencio de esa misma tarjeta a través de PipeWire. El ajuste se aplica a lo que salga por sus altavoces. El panel refleja también los cambios hechos por otro control, como el [encoder del banco de pruebas](../../docs/experiments/rotary-audio.md).

En Configuración, **Conversación** controla `lux-voice.service` y **Modo de voz** elige pulsación mantenida o GPT-Live 1.1. Los dos ajustes quedan guardados por separado en la Pi.

La tarjeta **Conversación** abre el pulsador web de ambos modos. El audio entra y sale por la Pi. Para activar esta función en una instalación existente, copia también la unidad actualizada `deploy/pi5/lux-voice.service` y recarga systemd. La unidad crea el directorio privado del socket que usa el panel.

Desde esta carpeta:

```sh
pnpm install --frozen-lockfile
pnpm check
pnpm dev
```

Para desplegar en la Pi, ejecuta `pnpm build` desde esta carpeta y activa la unidad de usuario desde la raíz del repositorio de Lux:

```sh
install -D -m 644 deploy/web/lux-web.service ~/.config/systemd/user/lux-web.service
systemctl --user daemon-reload
systemctl --user enable --now lux-web.service
```

El panel escucha en la LAN en el puerto 4321. El servidor de Node y la conversación de Lux tienen unidades de usuario independientes.
