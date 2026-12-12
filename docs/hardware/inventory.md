# Instalado o usado en pruebas

**Alcance.** Material empleado en el robot y en el banco.
**Estado.** Historial de uso. Verificar conexiones antes de actuar.

| Pieza | Uso conocido |
| --- | --- |
| Raspberry Pi 5 | Equipo principal, Raspberry Pi OS de 64 bits, cámara CSI, audio USB y servicios de Lux. |
| Raspberry Pi Pico WH (RP2040) | Placa del robot. Ejecuta el firmware de telemetría y control de Lux. Se destina a los motores, los drivers y los sensores ligados al movimiento, como la IMU. |
| Raspberry Pi Pico 2 W (RP2350) | Placa de banco para experimentar con sensores y programas en la mesa mientras la Pico WH mantiene el control y la telemetría de Lux. |
| Tarjeta de sonido USB Unitek, micrófono y altavoces pequeños | Reproducción probada. Entrada USB de Lux usada para conversación. El BlackShark del PC se usa para la herramienta de notas de voz. |
| Logitech MX Brio | Cámara USB probada con FFmpeg, YuNet y MediaPipe. |
| Cámara CSI | Directo y foto probados en el panel. El soporte motorizado es otra tarea. |
| GameSir G7 Pro 8K | Mando que el usuario quiere usar para conducir. BLE directo a la WH verificado. La Pi muestra telemetría. |
| Tracción TT | Motores amarillos cableados y ruedas, sin encoders instalados. Primer conjunto presentado y atornillado a madera. [Guía de integración y calibración](drivetrain.md) · [Pedidos](purchases.md). |
| Kit Freenove y protoboard | Material de aprendizaje. Los montajes, pines y resultados de cada sensor se documentan en el [registro de experimentos](../experiments/README.md). |
