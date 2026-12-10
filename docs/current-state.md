# Estado actual de Lux OS

## Cámara USB · 10 de diciembre de 2026

El panel **Cámara** permite elegir entre CSI y USB. La Logitech MX Brio conectada a la Pi 5 entregó vídeo en directo a 1280 × 720 y una foto JPEG desde los endpoints del panel. Se comprobó el cambio a USB con el selector en el navegador. La Pi no detectó una cámara CSI conectada durante esta prueba.

La Pi 5 tiene un entorno de visión en `~/.local/share/lux-vision/venv` con `opencv-python-headless==5.1.0.95` y `numpy==2.5.5`. Desde ese entorno, OpenCV leyó diez fotogramas de la Brio a 1280 × 720 usando el stream USB del panel y convirtió un fotograma a escala de grises. El panel estaba utilizando la cámara durante la comprobación de acceso directo.

El panel permite activar el seguimiento facial de la cámara USB. Se confirmó una detección con la Brio y la aparición del recuadro en el navegador. Al desactivar el seguimiento, el recuadro desapareció y el directo siguió visible. [Pruebas y recuperación del detector](experiments/usb-face-tracking.md)

La opción **Gestos** de la cámara USB detecta peinetas con MediaPipe y mantiene un contador por pestaña. Se comprobó que la detección de gestos y la facial reciben resultados a la vez con la Brio. [Pruebas y recuperación del detector de mano](experiments/usb-hand-gestures.md)

## Movimiento · 8 de diciembre de 2026

La Pico WH arranca `pico/main.py`, que recibe el GameSir por BLE con `gamepad.py`, calcula las cuatro órdenes con `drive.py` y emite telemetría `LUXRC1` por USB. En la Pi, `lux-drive.service` lee el puerto y el panel **Movimiento** muestra la entrada del mando y una simulación de tracción. La API recibió entradas de ambos sticks y órdenes de avance, marcha atrás, giro, rotación y freno. La instalación RC reserva el USB de la Pico para movimiento. La voz queda disponible desde la web. [Firmware y restauración](recovery.md#instalar-el-firmware-rc-de-la-pico)

Comprobación de referencia del **5 de diciembre de 2026**. El código comprobado de la aplicación procede de `549597f` en `main`. La situación física puede cambiar al desconectar dispositivos o después de una prueba.

| Componente | Evidencia |
| --- | --- |
| Pi 5 | SSH respondió. Las unidades de usuario `lux-os.service` y `lux-web.service` estaban activas y habilitadas. `lux-conversacion.service` estaba inactiva y deshabilitada. |
| Código instalado | Los SHA-256 de `main.py`, `identity.txt`, `hardware.txt`, `dialogue.py`, `service.py`, el controlador web de volumen y la copia de `pico/main.py` instalada **en la Pi** coincidieron con Windows. |
| Pico | Un dispositivo USB serie y el panel marcó la Pico disponible. El firmware activo se comprobó previamente durante su instalación y mediante el botón. El cotejo de esta fecha se hizo sobre la copia en la Pi. |
| Voz | `main.py --list` mostró conversación activa. La última demostración de conversación fue con el botón físico. La comprobación de esta fecha consultó el servicio y cotejó código. |
| Panel | `/api/status` respondió en la Pi, puerto 4321. Cámara, Pico, entrada y salida de audio disponibles. La tarjeta USB informa estado desconocido de ambos jacks. El endpoint de estado distingue la enumeración del dispositivo de la presencia física de un conector. |
| Entorno web | La Pi ejecuta Node v24.23.0. El panel Astro/React/TypeScript se construye para Node con `modules/web/pnpm-lock.yaml`. |

## Voz desde el panel · 7 de diciembre de 2026

La tarjeta **Conversación** admite pulsación mantenida y GPT-Live desde el navegador. La Pi conserva la captura, la reproducción y las preferencias de voz. Se desplegó el panel con la Pico desconectada y se verificó el enlace con ambos controladores mediante captura y sesión simuladas. El usuario confirmó GPT-Live desde la web.

El primer ensayo real de pulsación mantenida transcribió y obtuvo la respuesta del modelo, pero falló al pasar el ajuste `live_volume` a Piper. Se desplegó la corrección que selecciona las opciones de Piper y pasaron 18 pruebas de Python en la Pi. Un turno con entrada sintética y respuesta de control completó Whisper, Piper y PipeWire. El servicio quedó listo en el modo clásico que estaba seleccionado. Queda repetir un turno con el micrófono real después del arreglo. [Guía de conversación](conversation-usage.md)

El panel desplegado admite grabación clásica sin mantener pulsado. Se comprobó en navegador con ratón y entrada táctil emulada, con el servicio de voz simulado para las pruebas de grabación. Soltar después del gesto conserva la captura. El panel mantiene la conexión hasta enviar o cancelar el turno.

El pulsador físico se dejó desactivado en la Pico. El 10 de diciembre se retir? la inicializaci?n de GP14 y GP15 del firmware RC. La voz se usa desde el panel.

## Voz · 6 de diciembre de 2026

Se desplegó la primera revisión de `identity.txt` y `hardware.txt`, junto con la carga del perfil personal opcional desde la configuración privada de la Pi. Se cotejaron los tres archivos instalados con el repositorio y se verificó que el servicio de conversación volviera a conectar con la Pico. Luna pasó los seis casos de texto del [ensayo de voz](experiments/conversation-tone.md), Piper sintetizó el saludo y el usuario oyó la reproducción de prueba. Sigue pendiente un turno con el botón y el micrófono para valorar el tono con el historial real.

La conversación por botón se controla desde **Configuración** y tiene su propia unidad, `lux-voice.service`. Se desplegó con la preferencia apagada. La API devolvió `enabled=false` y `running=false`, incluso después de intentar arrancar la unidad desde systemd. En el navegador se comprobó que la página muestra el estado guardado y que el interruptor envía el estado contrario con una respuesta simulada. La prueba de encendido con el hardware queda para cuando el usuario elija activarlo.

Configuración incorpora GPT-Live 1.1. Se comprobó una sesión de audio sintético y el usuario confirmó la conversación y el cierre con el botón y el audio USB. Después de esa prueba el servicio estaba apagado. Se ajustó la pista de GPT-Live a `0.75` y los avisos de Piper conservan `0.60`. [Ensayo GPT-Live](experiments/gpt-live-voice.md)

## Ensayo de IMU · 7 de diciembre de 2026

La sección **Sensores → IMU** está desplegada en la Pi. La prueba básica verificó los seis ejes, la corrección del cero del giroscopio y la detección de giros y pausas sobre la mesa. La placa marcada MPU-6050 se identificó como MPU-6500 (`0x70`). Al cerrar se detuvo `lux-imu`, la API pasó a `offline` y la Pico volvió a emitir la señal del programa habitual. [Ficha de la IMU](experiments/imu-mpu6050.md)

## Mando de audio · 7 de diciembre de 2026

El panel Audio refleja el volumen y silencio de la salida USB al cambiar desde otro control. El usuario validó y dio por terminado el [ensayo en RAM del encoder HW-040](experiments/rotary-audio.md). Se detuvo el lector temporal, la Pico recuperó su programa habitual y la voz quedó activa en modo clásico.

El deslizador de volumen sigue disponible mientras se guarda un ajuste. Las lecturas externas esperan hasta soltar el control y una respuesta atrasada conserva el valor más reciente elegido por el usuario. En Playwright se reprodujo el bloqueo anterior y se comprobó la corrección en el panel desplegado con respuestas demoradas simuladas, además de teclado y silencio.

## Detección de cámara · 7 de diciembre de 2026

Con la cámara CSI desconectada, `rpicam-hello --list-cameras` seguía enumerando el OV5647 y el directo devolvía 503. La portada ahora pide un fotograma antes de habilitar la cámara. Se comprobó en la Pi que la API devuelve `unavailable` y la tarjeta muestra **Sin señal** deshabilitada. El caso con un fotograma válido y el caso de sensor sin enumerar se probaron con comandos simulados. [Ficha de cámara](experiments/csi-camera.md)

## Capacidad disponible

- **Conversación con pulsación mantenida.** Al terminar la captura, la Pi encadena ALSA, Whisper.cpp local, modelo de texto y Piper con la voz española `es_ES-sharvard-medium`. PipeWire reproduce la respuesta. Las pulsaciones durante procesamiento o reproducción se descartan. Si se habilita el pulsador físico en el firmware, la Pico informa GP14 por USB y la Pi concede el LED verde de GP15 al iniciar la captura.
- **Memoria de Lux.** `modules/conversation/dialogue.py` compone el prompt con identidad, información del robot, recuerdos y diálogo. Usa SQLite con FTS5, ocho turnos recientes, fragmentos anteriores y comandos explícitos para guardar, recuperar, corregir u olvidar. El modo pez conserva un contexto breve en RAM. La memoria de Lux vive en la Pi y la memoria de trabajo de Codex está en Engram en Windows.
- **Cámara.** La tarjeta se habilita según la detección de CSI. La vista pide un flujo MJPEG a demanda y permite descargar una foto. El usuario recibió y vio una foto de prueba. Movimiento y reconocimiento facial figuran desactivados.
- **Audio.** La sección Audio expone volumen y silencio de la salida USB. `tools/voice-messenger/` envía una grabación WAV del micrófono del PC por SSH para reproducirla en Lux. Su alcance es el de una nota de voz.
- **Funciones en espera.** La tracción sigue pendiente de integración. El sistema todavía se está usando sobre la mesa.

## Herramientas y referencias

| Ubicación | Uso |
| --- | --- |
| [Índice de experimentos](experiments.md) | Acceso a las fichas de banco, incluidas las de Pico Clima y el prototipo Rust de voz. |
| `tools/voice-messenger/` | Aplicación Windows de notas de voz, con guía propia. |
| `pico/deploy_pico.py` | Cargador puntual con copia de retorno y comprobación del firmware. |
| [Inventario inicial](inventory.md) | Origen de la instalación y de los servicios antiguos. |

Guía de reinstalación en [Recuperación](recovery.md). El [trabajo pendiente](backlog.md) indica cuáles de estas funciones requieren otra prueba o desarrollo.
