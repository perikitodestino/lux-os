# Índice de experimentos de LuxOS

Busca una prueba por su nombre, componente o GPIO. Cada ficha empieza con su alcance y estado. El [estado actual](current-state.md) recoge lo que está desplegado y las fichas conservan cómo se comprobó.

| Área | Ficha | Términos de búsqueda | Qué se probó |
| --- | --- | --- | --- |
| Movimiento | [Paso a paso Freenove](experiments/freenove-stepper.md) | 28BYJ-48, ULN2003, GP15, GP14, GP13, GP12 | Vuelta nominal en RAM y recuperación de la telemetría RC. |
| Movimiento | [GameSir por Bluetooth en la Pico WH](experiments/gamesir-ble-input.md) | GameSir G7 Pro 8K, BLE, HID, 0x1812, mando, stick, RC | Conexión directa y lectura de A, B, X, Y y del eje horizontal izquierdo. |
| Sensores | [IMU MPU-6500](experiments/imu-mpu6050.md) | MPU-6050, HW-123E, I²C, GP4, GP5, acelerómetro, giroscopio | Identificación, panel en directo, corrección del cero y giros sobre la mesa. |
| Sensores | [PIR de movimiento · HC-SR501](experiments/pir-hc-sr501.md) | PIR, HC-SR501, GP8, GP20, powerboard, hub USB | Detección, masa común y tiempos de retención. |
| Pico | [GPIO, LED y Morse](experiments/pico-led-morse.md) | GPIO, LED, Morse, GP16, GP20, Thonny | Primeras pruebas de salida y LED externo. |
| Sensores | [Ultrasonidos y divisor de tensión](experiments/ultrasonic-distance.md) | ultrasonidos, distancia, Echo, Trig, GP16, GP18, 10 kΩ | Lecturas con divisor resistivo en Echo. |
| Pico | [LCD1602 I²C de Freenove](experiments/lcd1602-i2c.md) | LCD1602, 1602IIC, PCF8574, 0x27, GP4, GP5, SDA, SCL, SDL, VBUS | Escritura y lectura de dos filas a distintas tensiones. |
| Sensores | [DHT11 y panel de temperatura · Pico Clima](experiments/dht11-climate-dashboard.md) | DHT11, Pico Clima, GP16, GP17, SQLite, Astro, humedad | Muestreo, palanca y panel web con histórico. |
| Movimiento | [Servo de plástico y montura para cámara](experiments/servo-camera-mount.md) | servo, PWM, SG92R, paleta, pan/tilt, cámara | Alimentación y pruebas de centro y recorrido. |
| Voz | [Pulsador y LED de grabación](experiments/push-to-talk-button.md) | pulsador, botón, LED verde, GP14, GP15, USB | Control físico de la captura. |
| Audio | [Altavoces, entrada USB y Piper](experiments/usb-audio-piper.md) | Unitek Y-247A, USB, altavoces, micrófono, Piper, Whisper, Sharvard | Pruebas de entrada, salida y selección de voz. |
| Audio | [Encoder HW-040 como mando de audio](experiments/rotary-audio.md) | encoder, HW-040, GP10, GP11, GP12, volumen, silencio | Prueba temporal de giro y clic con actualización del panel. |
| Audio | [Voz de escritorio en Rust](experiments/rust-desktop-tts.md) | Rust, TTS, SSH, lux-dice, Windows | Envío de texto desde Windows para sintetizar en la Pi. |
| Voz | [Conversación y activación por nombre](experiments/voice-wake-word.md) | wake word, activación por nombre, Lux, Whisper, ALSA, botón | Prototipo conversacional e intento de activación por nombre. |
| Voz | [Tono y saludo de Lux](experiments/conversation-tone.md) | system prompt, Luna, Piper, tono, saludo, Lux, Luz, emojis, perfil | Pruebas de personalidad, perfil y respuesta oral. |
| Voz | [GPT-Live 1.1](experiments/gpt-live-voice.md) | GPT-Live, voz a voz, GP14, WebSocket, PCM, Piper | Sesión de voz nativa y elección de modo. |
| Cámara | [Cámara CSI](experiments/csi-camera.md) | CSI, cámara, foto, MJPEG, vídeo, pan/tilt | Captura de fotos y vista de cámara en el panel. |
| Cámara | [Seguimiento facial con la cámara USB](experiments/usb-face-tracking.md) | MX Brio, USB, YuNet, OpenCV, cara | Recuadro en directo y detección del desvío respecto al centro de la imagen. |
| Cámara | [Detección de peinetas con la cámara USB](experiments/usb-hand-gestures.md) | MX Brio, gestos, peineta, mano, contador, MediaPipe | Detección, confirmación temporal y recuento en el panel. |
| Web | [Entorno web](experiments/astro-web-environment.md) | Astro, React, Node, SSR, panel | Ensayo temporal de compilación y respuesta local. |
