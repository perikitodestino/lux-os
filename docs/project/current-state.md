# Estado actual de Lux

**Alcance.** Última evidencia por componente, desde Windows hasta el robot.
**Estado.** 17 de diciembre de 2026. Primeras maniobras el día 16. Ensayos de conducción en pausa. Las comprobaciones del panel corresponden al día 16.

## Dónde retomar

1. **Primero el stick.** Persisten atascos en diagonales a fondo. El [estudio de cuatro sectores](../experiments/stick-sectors.md) incluye simulador de escritorio, resultados y alternativas. No se ha elegido ni instalado ese algoritmo.
2. **Distinguir las versiones.** El [ensayo RC50H](../hardware/drivetrain.md#registro) funcionó en RAM. Tras perder alimentación se pierde ese programa. El arranque residente sigue siendo de telemetría. El usuario quiere trabajar con archivos persistentes en la WH dedicada al robot. La integración está pendiente.
3. **Acceso a la WH.** El POCO F7 alimenta la placa mediante adaptador OTG. Para archivos persistentes usar [el cliente USB y Wi-Fi](../installation/pico.md) desde Windows o la Pi 5. El mando sigue comunicándose directamente con la WH por Bluetooth.

## Última evidencia por componente

| Área | Comprobación y límites |
| --- | --- |
| Pi 5 | Raspberry Pi OS de 64 bits. Instalación en `~/.local/share/lux-os/{pi5,web,voice-env}`. Panel, voz y lector de movimiento activos. El lanzador general ejecuta el módulo de sensores para el control de la luz. |
| Panel | [LuxOS](../../luxos/web/README.md) instalado en la Pi. Rediseño oscuro, navegación lateral, búsqueda, diagnóstico, experimentos y juegos separados. Pausa visual manual por pestaña, automática en segundo plano y navegación con Astro ClientRouter. [Pruebas del día](../design/quality-checklist.md). |
| Pico WH | RP2040 confirmada por USB y autenticada por red. El 17 se añadió el servicio de transferencia al arranque de telemetría y se comprobaron los hashes de los módulos de movimiento antes y después. Se mantiene la diferencia de wheel_output.py respecto al PC observada el día 16. Evitar despliegues masivos para cambios puntuales. |
| Movimiento | Cuatro TT sin encoder sobre madera, KAVAN y un Cytron con un canal por lado. El usuario condujo y giró con el GameSir. El PC suministraba USB a la WH. La Pi 5 no intervino en la conducción. El [rearme al centrar](../experiments/gamesir-ble-input.md) se probó antes en telemetría. Queda medir la parada física ante pérdida de enlace. |
| Banco | [Pico 2 W](../../experiments/pico2w/README.md) con MicroPython 1.29.0 verificado por USB en la Pi 5. En la prueba del 12 de diciembre sustituyó físicamente a la WH. Movimiento e IMU offline. [BMP180 y DHT11](../experiments/bmp180-barometer.md) validados y desconectados. [Chispa al vuelo](../experiments/touch-flight.md) sigue publicado. La prueba del [HW-484 y la Govee H6008](../experiments/sound-sensor.md) utiliza el USB del banco. El 16 de diciembre el panel no detectaba ninguna Pico. |
| Voz | El panel respondió con modo clásico encendido y en espera. Configuración y preferencias conservaron sus hashes. GPT-Live y el bloqueo de grabación están integrados. [Uso y memoria](../luxos/conversation-usage.md). |
| Respaldo del personaje | Se conserva la copia completa del 13 de diciembre de 2026. El 16 de diciembre, después del despliegue web, se verificó otra copia privada de estado en Windows con SHA-256, integridad de ambas bases SQLite y las 15 fuentes web del manifiesto. [Carpeta del personaje](../../character/README.md). |
| Visión y audio | En la revisión del 16 de diciembre la API indicó ausencia de cámara, micrófono y salida de sonido. La [Brio y YuNet](../experiments/usb-face-tracking.md), [gestos](../experiments/usb-hand-gestures.md) y el audio tienen pruebas anteriores. En la revisión anterior se cargaron ambos detectores con un fotograma negro generado, sin repetir la captura física. |

Consulta [los pendientes](backlog.md) para próximos pasos y [la guía de instalación](../installation/recovery.md) para reproducir el entorno.
