# Panel web de LuxOS

**Alcance.** Panel Astro, React y TypeScript de la Pi 5.
**Estado.** Aplicación Node independiente, desplegada en el puerto 4321.

## Uso

Abre [LuxOS en la red local](http://lux.local:4321/). El panel está en español y usa un tema oscuro. El menú es plegable y recuerda su tamaño en el navegador. Ctrl + K (⌘ K en Mac) busca también por sensor, modelo o función. Escape cierra la búsqueda. La campana resume los dispositivos. El botón entre la búsqueda y la campana pausa o reanuda las lecturas de esta pestaña. Al ocultarla se pausan automáticamente. Al volver se respeta la pausa manual, incluso al navegar o recargar. [Comportamiento por sección](../../docs/design/interaction.md#pausa-del-panel). Para agregar una sección o revisar una pantalla, empieza por la [guía de diseño](../../docs/design/README.md).

- **Resumen** reúne actividad y accesos rápidos. La acción Hablar con Lux abre el control sin empezar a grabar. Si hay salida de sonido, el botón de volumen de la fila Audio alterna el silencio.
- **Robot** reúne Conversación, Cámara, Audio y Movimiento. La simulación representa las [consignas de la Pico](../../docs/luxos/protocols/drive.md). Sensores integrados, Navegación y Energía quedan reservados.
- **Laboratorio** separa [Experimentos](src/pages/experiments/index.astro) de [Juegos](src/pages/games/index.astro). Los marcadores de `/sensors/` llevan al banco. Se conservan `/sound/` y `/flight/`. El catálogo puede filtrar pruebas con lecturas recientes. Entrar al catálogo no carga programas en las placas.
- **Sistema** reúne el diagnóstico del equipo y la configuración de voz.

## Datos del resumen

[El colector](src/server/system.ts) toma muestras cada dos segundos desde la primera consulta. Se conserva un máximo de 60 muestras en RAM por proceso. El reinicio de Node vacía la ventana. La CPU se calcula por diferencia entre contadores de tiempo de todos los núcleos. Cada barra corresponde a una muestra del último minuto con escala relativa al máximo de la ventana. La frecuencia se lee del primer núcleo. La temperatura proviene de la primera zona térmica de la Pi. La memoria se calcula con MemAvailable de Linux y el disco se refiere al volumen desde el que se ejecuta la web.

El mapa de red suma los bytes recibidos y transmitidos por segundo en las interfaces distintas de la de bucle local. Incluye el propio tráfico del panel. Se lee de arriba abajo por columnas, de izquierda a derecha. La intensidad es relativa al pico de los dos últimos minutos. Las celdas discontinuas indican que falta una muestra. Para inspeccionar valores, usa el puntero o las flechas con el gráfico enfocado.

La portada pide `/api/overview` cada dos segundos. Las demás vistas consultan una versión sin historial cada cinco segundos. El colector consulta en bloque el estado de cuatro servicios de usuario con una caché de tres segundos. Los indicadores de presencia USB no verifican modelos ni autorizan operaciones de firmware.

## Vídeo, audio y conversación

En **Cámara** se puede elegir CSI o USB, descargar un JPEG del directo y activar el seguimiento facial y los gestos en USB. Consulta la preparación de [OpenCV y YuNet](../../docs/experiments/usb-face-tracking.md) y [MediaPipe](../../docs/experiments/usb-hand-gestures.md) para restaurar la detección en otra instalación.

La vista inicia la cámara a demanda, comparte una captura por fuente entre las pestañas abiertas y libera el sensor al cerrar la última vista. El vídeo se sirve como MJPEG a 15 FPS. CSI usa `rpicam-vid` a 640 × 480 y USB usa FFmpeg a 1280 × 720. La descarga de fotos se guarda en el navegador.

La portada consulta `/api/status` cada tres segundos. Cuando la Pi enumera la cámara CSI, el panel comprueba que entregue un fotograma antes de marcarla como detectada. Si solo se detecta USB y el enlace no especifica una fuente, se selecciona USB. Las consultas de audio omiten esta comprobación de vídeo. La comprobación reutiliza el directo si ya está abierto y, en reposo, conserva el resultado durante quince segundos. El estado de la Pico indica si aparece por USB y el de conversación si su servicio está activo. El audio distingue los puertos de captura y reproducción de la tarjeta ALSA `Device` (configurable con `LUX_AUDIO_CARD`). El estado de los jacks solo se puede mostrar cuando PipeWire lo conoce. El adaptador Unitek de Lux expone la entrada y la salida, pero informa disponibilidad desconocida en ambos jacks.

La sección Audio ajusta el volumen de salida (0–100 %) y el silencio de esa misma tarjeta a través de PipeWire. El ajuste se aplica a lo que salga por sus altavoces. El panel refleja también los cambios hechos por otro control, como el [encoder del banco de pruebas](../../docs/experiments/rotary-audio.md).

En Configuración, **Conversación** controla `lux-voice.service` y **Modo de voz** elige pulsación mantenida o GPT-Live 1.1. Los dos ajustes quedan guardados por separado en la Pi.

La sección **Conversación** abre el pulsador web de ambos modos. El audio entra y sale por la Pi. Para activar esta función en una instalación existente, copia también la unidad actualizada `deploy/pi5/lux-voice.service` y recarga systemd. La unidad crea el directorio privado del socket que usa el panel.

## Desarrollo y despliegue

Para trabajar desde esta carpeta ejecuta los siguientes comandos.

```sh
pnpm install --frozen-lockfile
pnpm check
node --test ../../tests/web/dashboard.test.mjs
pnpm dev
```

Para desplegar desde el repositorio sigue la [guía de servicios](../../docs/installation/services.md). Compila con `pnpm build` y mantén el directorio web junto a `pi5/`. Para una primera instalación la unidad de usuario se activa desde la raíz del repositorio de Lux.

```sh
install -D -m 644 deploy/web/lux-web.service ~/.config/systemd/user/lux-web.service
systemctl --user daemon-reload
systemctl --user enable --now lux-web.service
```

El panel escucha en la LAN en el puerto 4321. El servidor de Node y la conversación de Lux tienen unidades de usuario independientes.

<a id="speaker-test"></a>

### Prueba de altavoces · 2026-12-18

En **Robot → Audio**, pulsa **Probar altavoces · 50 %**. El mismo botón cambia a **Parar prueba**. La Pi reproduce el tema completo (3:25) si nadie lo detiene. Cambiar de sección o pausar las lecturas deja la música sonando. Vuelve a Audio para detenerla. El micrófono y la conversación quedan fuera de esta prueba.

El panel envía `PATCH /api/audio/volume` con `{"test":true}` o `{"test":false}`. El estado incluye `testing` y `testFailed`. Mientras suena, el panel bloquea los ajustes de volumen y silencio.

Audio reproduce en la Pi el archivo local `~/.local/share/lux-media/test.mp3` mediante speaker_test.py, Python 3, wpctl y pw-play con soporte MP3. Para reinstalar el tema original, crea el directorio y descarga [Carefree](https://incompetech.com/music/royalty-free/mp3-royaltyfree/Carefree.mp3) de Kevin MacLeod (incompetech.com), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). El MP3 queda fuera de Git. Si se cambia, actualiza los créditos y duración en VolumeControl.tsx.

El 50 % y la activación del sonido afectan a la salida USB compartida durante la prueba. Al parar, terminar o cerrarse la entrada del proceso se recuperan volumen y silencio previos. Un corte de alimentación puede impedir la restauración. Verificado en salida virtual PipeWire de la Pi, el usuario confirmó que oyó la canción en los altavoces.

### Reproductor · 18 de diciembre de 2026

Laboratorio → Reproductor (/player/) permite elegir un MP3 de hasta 512 MiB y enviarlo para reproducirlo en la Pi con el volumen y silencio de Audio. La pausa visual y la pausa de audio conservan la pista. Al salir del Reproductor, pulsar Parar o terminar el audio, se detiene la reproducción y se borra el MP3 temporal. El progreso es una estimación temporal. Si el navegador pierde el aviso de salida, la Pi limpia la pista en dos minutos sin señal de la pestaña que la cargó. La prueba al 50 % y el reproductor se excluyen.

La Pi requiere ffprobe (FFmpeg) y pw-play con soporte MP3. POST /api/player recibe la carga por bloques y controla la reproducción. GET consulta el estado. La pista temporal usa `~/.local/share/lux-media/session-player.mp3`, fuera de Git. Al iniciar el servidor se limpian los restos de esa pista y de su carga. Los antiguos `player.mp3` y `player.mp3.json` quedan fuera de esta limpieza.

Desplegado en la Pi 5. Compilación, comprobación Astro y pruebas del panel correctas. En una instancia aislada se verificaron carga, pausa, reanudación y parada con el proceso de sonido simulado. Página y estado verificados por LAN. La eliminación de la pista al parar y al cerrar el proceso de reproducción se verificó en la Pi con salida simulada. Pendiente escucha física del reproductor.
