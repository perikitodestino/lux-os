# Instalado o usado en pruebas

**Alcance.** Material empleado en el robot y en el banco.
**Estado.** Historial de uso. Verificar conexiones antes de actuar.

| Pieza | Uso conocido |
| --- | --- |
| Raspberry Pi 5 | Equipo principal, Raspberry Pi OS de 64 bits, cámara CSI, audio USB y servicios de Lux. |
| Raspberry Pi Pico WH (RP2040) | Placa del robot. Telemetría residente y primera conducción por PWM en RAM. [Estado de las versiones](../project/current-state.md). |
| Raspberry Pi Pico 2 W (RP2350) | Placa de banco para experimentar con sensores y programas en la mesa mientras la Pico WH mantiene el control y la telemetría de Lux. |
| Tarjeta de sonido USB Unitek, micrófono y altavoces pequeños | Reproducción probada. Entrada USB de Lux usada para conversación. El BlackShark del PC se usa para la herramienta de notas de voz. |
| Logitech MX Brio | Cámara USB probada con FFmpeg, YuNet y MediaPipe. |
| Cámara CSI | Directo y foto probados en el panel. El soporte motorizado es otra tarea. |
| GameSir G7 Pro 8K | Conducción real por BLE directo a la WH. El panel de la Pi usa el programa residente de telemetría. |
| Tracción TT | Cuatro TT amarillos y cuatro ruedas montados en madera, sin encoders. Un Cytron MDD3A y batería KAVAN RX de 4,8 V y 2000 mAh usados en suelo. [Guía de tracción](drivetrain.md) · [Pedidos](purchases.md). |
| Kit Freenove y protoboard | Material de aprendizaje. Los montajes, pines y resultados de cada sensor se documentan en el [registro de experimentos](../experiments/README.md). |
