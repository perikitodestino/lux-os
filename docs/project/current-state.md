# Estado actual de Lux

**Alcance.** Última evidencia por componente, desde Windows hasta el robot.
**Estado.** Comprobación del 12 de diciembre de 2026. La conexión de periféricos puede cambiar.

| Área | Comprobación y límites |
| --- | --- |
| Pi 5 | Raspberry Pi OS de 64 bits. Instalación en `~/.local/share/lux-os/{pi5,web,voice-env}`. Panel, voz y lector de movimiento activos. El lanzador general ejecuta el módulo de sensores para el control de la luz. |
| Pico WH | Se leyó «Raspberry Pi Pico W with RP2040». Los cuatro SHA-256 de firmware coinciden con las fuentes. Se conservó su configuración Wi-Fi privada. Tras la comprobación volvió `LUXRC1` por USB, en búsqueda y con cuatro ceros. |
| Movimiento | GameSir BLE y [rearme tras centrar](../experiments/gamesir-ble-input.md) comprobados anteriormente. Hay simulación de consignas con rampa de inversión. El usuario ha montado un TT y una rueda en madera. Sin PWM de tracción ni validación física. [Reanudar la integración](../hardware/drivetrain.md). |
| Banco | [Pico 2 W](../../experiments/pico2w/README.md) con MicroPython 1.29.0 verificado por USB en la Pi 5. En esta sesión sustituyó físicamente a la WH. Movimiento e IMU offline. [BMP180 y DHT11](../experiments/bmp180-barometer.md) validados y desconectados. [Chispa al vuelo](../experiments/touch-flight.md) sigue publicado. El USB del banco está dedicado al [HW-484 y la Govee H6008](../experiments/sound-sensor.md). |
| Voz | El panel respondió con modo clásico encendido y en espera. Configuración y preferencias conservaron sus hashes. GPT-Live y el bloqueo de grabación están integrados. [Uso y memoria](../luxos/conversation-usage.md). |
| Respaldo del personaje | El 13 de diciembre de 2026 se verificaron en Windows una copia completa y otra de estado, con integridad de las dos bases SQLite comprobada. La copia de estado y la base real de la Pi coincidían en el recuento de turnos. [Carpeta del personaje](../../character/README.md). |
| Visión y audio | Al verificar el despliegue, solo la Pico figuraba en USB. API sin cámara ni tarjeta USB de audio, volumen 503. La [Brio y YuNet](../experiments/usb-face-tracking.md), [gestos](../experiments/usb-hand-gestures.md) y el audio tienen pruebas anteriores. Se cargaron ambos detectores con un fotograma negro generado, sin repetir la captura física. |

Consulta [los pendientes](backlog.md) para próximos pasos y [la guía de instalación](../installation/recovery.md) para reproducir el entorno.
