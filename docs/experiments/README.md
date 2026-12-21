# Índice de experimentos de Lux

**Alcance.** Pruebas por modelo, GPIO, objetivo y alias.
**Estado.** Registro histórico y resultados de integración.

> **Cambio del 19/12/2026.** Plataforma Pico 2 W (RP2350), banco Pico WH (RP2040). Las pruebas anteriores conservan la placa original. Verificar identidad y puerto antes de repetirlas.

Busca una prueba por su nombre, componente o GPIO. Cada ficha empieza con su alcance y estado. Las pruebas anteriores al reparto de placas conservan su cableado histórico. Para repetirlas usa el [banco RP2040](../../experiments/pico-wh/README.md). El [estado actual](../project/current-state.md) recoge lo que está desplegado y las fichas conservan cómo se comprobó.

| Área | Ficha | Términos de búsqueda | Qué se probó |
| --- | --- | --- | --- |
| Movimiento | [Paso a paso Freenove](freenove-stepper.md) | 28BYJ-48, ULN2003, GP15, GP14, GP13, GP12 | Vuelta nominal en RAM y recuperación de la telemetría RC. |
| Movimiento | [GameSir por Bluetooth en la Pico WH](gamesir-ble-input.md) | GameSir G7 Pro 8K, BLE, HID, 0x1812, mando, stick, RC | Conexión directa y lectura de A, B, X, Y y del eje horizontal izquierdo. |
| Movimiento | [Diagonales del stick](stick-sectors.md) | GameSir, RC50H, sectores, rotación, histéresis, PWM, rampas | Comparación de órdenes por lado y cambios de dirección. Simulación local sin hardware. |
| Entrada | [Chispa al vuelo](touch-flight.md) | TTP223, sensor táctil, GP16, GP28, juego | Juego web y entrada física por USB validados tras corregir SIG y GND. |
| Sensores | [HW-484 de sonido](sound-sensor.md) | HW-484, micrófono, sonido, A0, D0, GP26, GP17, Govee H6008, palmadas | Ajuste de sensibilidad y control de luz por doble palmada. |
| Sensores | [BMP180 y DHT11 de banco](bmp180-barometer.md) | BMP180, DHT11, temperatura, humedad, presión, altura, GP4, GP5, GP21, I²C0 | Comparación de temperaturas en directo por USB, altura con cero local. |
| Sensores | [IMU MPU-6500](imu-mpu6050.md) | MPU-6050, HW-123E, I²C, GP4, GP5, acelerómetro, giroscopio | Identificación, panel en directo, corrección del cero y giros sobre la mesa. |
| Sensores | [PIR de movimiento · HC-SR501](pir-hc-sr501.md) | PIR, HC-SR501, GP8, GP20, powerboard, hub USB | Detección, masa común y tiempos de retención. |
| Pico | [GPIO, LED y Morse](pico-led-morse.md) | GPIO, LED, Morse, GP16, GP20, Thonny | Primeras pruebas de salida y LED externo. |
| Sensores | [Ultrasonidos y divisor de tensión](ultrasonic-distance.md) | ultrasonidos, distancia, Echo, Trig, GP16, GP18, 10 kΩ | Lecturas con divisor resistivo en Echo. |
| Pico | [LCD1602 I²C de Freenove](lcd1602-i2c.md) | LCD1602, 1602IIC, PCF8574, 0x27, GP4, GP5, SDA, SCL, SDL, VBUS | Escritura y lectura de dos filas a distintas tensiones. |
| Sensores | [DHT11 y panel de temperatura · Pico Clima](dht11-climate-dashboard.md) | DHT11, Pico Clima, GP16, GP17, SQLite, Astro, humedad | Muestreo, palanca y panel web con histórico. |
| Movimiento | [Servo de plástico y montura para cámara](servo-camera-mount.md) | servo, PWM, SG92R, paleta, pan/tilt, cámara | Alimentación y pruebas de centro y recorrido. |
| Voz | [Pulsador y LED de grabación](push-to-talk-button.md) | pulsador, botón, LED verde, GP14, GP15, USB, entrada flotante | Control histórico, lecturas con y sin resistencias internas y restauración. |
| Audio | [Altavoces, entrada USB y Piper](usb-audio-piper.md) | Unitek Y-247A, USB, altavoces, micrófono, PAM8403, Piper, Whisper, Sharvard, AGC, ganancia | Montaje, mezclador, cuatro tomas sin recorte y pruebas de voz. |
| Audio | [Encoder HW-040 como mando de audio](rotary-audio.md) | encoder, HW-040, GP10, GP11, GP12, volumen, silencio | Prueba temporal de giro y clic con actualización del panel. |
| Audio | [Voz de escritorio en Rust](rust-desktop-tts.md) | Rust, TTS, SSH, lux-dice, Windows | Envío de texto desde Windows para sintetizar en la Pi. |
| Voz | [Conversación y activación por nombre](voice-wake-word.md) | wake word, activación por nombre, Lux, Whisper, ALSA, botón | Prototipo conversacional e intento de activación por nombre. |
| Voz | [Tono y saludo de Lux](conversation-tone.md) | system prompt, Luna, Piper, tono, saludo, Lux, Luz, emojis, perfil | Pruebas de personalidad, perfil y respuesta oral. |
| Voz | [GPT-Live 1.1](gpt-live-voice.md) | GPT-Live, voz a voz, GP14, WebSocket, PCM, Piper | Sesión de voz nativa y elección de modo. |
| Cámara | [Cámara CSI](csi-camera.md) | CSI, cámara, foto, MJPEG, vídeo, pan/tilt | Captura de fotos y vista de cámara en el panel. |
| Cámara | [Seguimiento facial con la cámara USB](usb-face-tracking.md) | MX Brio, USB, YuNet, OpenCV, cara | Recuadro en directo y detección del desvío respecto al centro de la imagen. |
| Cámara | [Detección de peinetas con la cámara USB](usb-hand-gestures.md) | MX Brio, gestos, peineta, mano, contador, MediaPipe | Detección, confirmación temporal y recuento en el panel. |
| Web | [Entorno web](astro-web-environment.md) | Astro, React, Node, SSR, panel | Ensayo temporal de compilación y respuesta local. |
