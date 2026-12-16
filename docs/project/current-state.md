# Estado actual de Lux

**Alcance.** Última evidencia por componente, desde Windows hasta el robot.
**Estado.** Panel y servicios comprobados el 16 de diciembre de 2026. Las pruebas físicas anteriores conservan sus propias fechas. La conexión de periféricos puede cambiar.

| Área | Comprobación y límites |
| --- | --- |
| Pi 5 | Raspberry Pi OS de 64 bits. Instalación en `~/.local/share/lux-os/{pi5,web,voice-env}`. Panel, voz y lector de movimiento activos. El lanzador general ejecuta el módulo de sensores para el control de la luz. |
| Panel | [Resumen híbrido de LuxOS](../../luxos/web/README.md) instalado en la Pi. Menú, buscador, diagnóstico, experimentos y juegos separados. [Diseño](../design/README.md) y [pruebas](../design/quality-checklist.md). |
| Pico WH | El 12 de diciembre se leyó «Raspberry Pi Pico W with RP2040». Los cuatro SHA-256 de firmware coinciden con las fuentes. Se conservó su configuración Wi-Fi privada. Tras la comprobación volvió `LUXRC1` por USB, en búsqueda y con cuatro ceros. |
| Movimiento | GameSir BLE y [rearme tras centrar](../experiments/gamesir-ble-input.md) comprobados anteriormente. Hay simulación de consignas con rampa de inversión. El usuario ha montado un TT y una rueda en madera. Sin PWM de tracción ni validación física. [Reanudar la integración](../hardware/drivetrain.md). |
| Banco | [Pico 2 W](../../experiments/pico2w/README.md) con MicroPython 1.29.0 verificado por USB en la Pi 5. En la prueba del 12 de diciembre sustituyó físicamente a la WH. Movimiento e IMU offline. [BMP180 y DHT11](../experiments/bmp180-barometer.md) validados y desconectados. [Chispa al vuelo](../experiments/touch-flight.md) sigue publicado. La prueba del [HW-484 y la Govee H6008](../experiments/sound-sensor.md) utiliza el USB del banco. El 16 de diciembre el panel no detectaba ninguna Pico. |
| Voz | El panel respondió con modo clásico encendido y en espera. Configuración y preferencias conservaron sus hashes. GPT-Live y el bloqueo de grabación están integrados. [Uso y memoria](../luxos/conversation-usage.md). |
| Respaldo del personaje | Se conserva la copia completa del 13 de diciembre de 2026. El 16 de diciembre, después del despliegue web, se verificó otra copia privada de estado en Windows con SHA-256, integridad de ambas bases SQLite y las 15 fuentes web del manifiesto. [Carpeta del personaje](../../character/README.md). |
| Visión y audio | En la revisión del 16 de diciembre la API indicó ausencia de cámara, micrófono y salida de sonido. La [Brio y YuNet](../experiments/usb-face-tracking.md), [gestos](../experiments/usb-hand-gestures.md) y el audio tienen pruebas anteriores. En la revisión anterior se cargaron ambos detectores con un fotograma negro generado, sin repetir la captura física. |

Consulta [los pendientes](backlog.md) para próximos pasos y [la guía de instalación](../installation/recovery.md) para reproducir el entorno.
