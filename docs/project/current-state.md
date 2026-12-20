# Estado actual de Lux

**Alcance.** Última evidencia por componente, desde Windows hasta el robot.
**Estado.** 18 de diciembre de 2026. Pi 5 migrada a la [distribución por versiones](../architecture/pi5-layout.md). Ensayos de conducción en pausa.

## Dónde retomar

1. **Conducción instalada.** [Control físico](../hardware/drivetrain.md#registro) permanente con cuatro sectores, margen de 7° y rampa común. Centrar con botones sueltos y mantener A para conducir. Soltar A para parar. B desarma.
2. **Próxima comprobación.** Primera prueba en suelo de esta versión cuando José Antonio lo indique. Valorar diagonales y pausa de inversión.
3. **Acceso a la Pico 2 W.** El POCO F7 alimenta la placa mediante adaptador OTG. Para archivos persistentes usar [el cliente USB y Wi-Fi](../installation/pico.md) desde Windows o la Pi 5. El mando sigue comunicándose directamente con la Pico 2 W por Bluetooth.

## Última evidencia por componente

| Área | Comprobación y límites |
| --- | --- |
| Pi 5 | Raspberry Pi OS de 64 bits. Raíz en ~/Lux con README.md. [Despliegue](../installation/deployment.md) activo f55fbd467bb2. Las cuatro unidades están habilitadas y activas, con cero reinicios por fallo al comprobar. La voz, el núcleo, la web y la telemetría son independientes. [Comprobaciones y retorno](../installation/services.md). |
| Panel | [LuxOS](../../luxos/web/README.md) instalado en la Pi. Rediseño oscuro, navegación lateral, búsqueda, diagnóstico, experimentos y juegos separados. Pausa visual y Astro ClientRouter. Audio prueba los altavoces al 50 %. Laboratorio incluye reproductor temporal. El 18 de diciembre respondieron las 15 rutas desde el PC, incluido el enlace anterior de sensores. [Verificaciones](../design/quality-checklist.md). |
| Pico 2 W (RP2350) | Se cotejaron los seis archivos de flash con Windows por SHA-256 tras reiniciar. El panel Movimiento permite aplicar de 0 a 100 % y avisa por encima del 75 %. Arranca al 50 %. El 19/12 recuperó el GameSir y la telemetría Wi-Fi de la Pi tras reinicio. PWM verificado sin batería y marcha física confirmada después por José Antonio. |
| Movimiento | Cuatro TT sin encoder sobre madera, KAVAN y un Cytron con un canal por lado. El usuario condujo y giró con el GameSir. El PC suministraba USB a la WH. La Pi 5 no intervino en la conducción. El [rearme al centrar](../experiments/gamesir-ble-input.md) se probó antes en telemetría. Queda medir la parada física ante pérdida de enlace. |
| Banco | WH (RP2040) desde el 19/12. Historial de la [Pico 2 W](../../experiments/pico-wh/README.md) con MicroPython 1.29.0 verificado por USB en la Pi 5. En la prueba del 12 de diciembre sustituyó físicamente a la WH. Movimiento e IMU offline. [BMP180 y DHT11](../experiments/bmp180-barometer.md) validados y desconectados. [Chispa al vuelo](../experiments/touch-flight.md) sigue publicado. La prueba del [HW-484 y la Govee H6008](../experiments/sound-sensor.md) utiliza el USB del banco. El 16 de diciembre el panel no detectaba ninguna Pico. |
| Voz | Modo clásico encendido y en reposo, Piper residente con Sharvard Medium. GPT-Live y el bloqueo de grabación siguen disponibles. En la migración se conservaron el perfil, preferencias, clave, ajustes de procesamiento y contenido lógico de ambas bases. [Uso y memoria](../luxos/conversation-usage.md). |
| Respaldo del personaje | Windows conserva una copia completa y otra de estado del 20/12 (14:24 y 14:25 UTC). Incluyen perfil, ambas bases SQLite y la configuración actual. La completa conserva los modelos y entornos de voz vigentes. Se comprobó el SHA-256 y la integridad de ambas bases. [Carpeta del personaje](../../character/README.md). |
| Visión y audio | Salida USB disponible al 70 %, sin silencio. Sin cámara ni Pico durante la migración. Se procesó una imagen negra con ambos detectores. Piper generó un WAV y Whisper reconoció la frase con un error al final. No hubo captura de micrófono, emisión por los altavoces ni turnos de pago. [Brio y YuNet](../experiments/usb-face-tracking.md) y [gestos](../experiments/usb-hand-gestures.md). |

Consulta [los pendientes](backlog.md) para próximos pasos y [la guía de instalación](../installation/recovery.md) para reproducir el entorno.

## Resultados de la agenda del 18 de diciembre

Se incorporaron GPT-Live Legacy, la invocación por «Lux» con activación configurable y continuación por voz, y los selectores persistentes de reconocimiento y síntesis, incluido Kokoro. Experimentos incorporó el control manual de la Govee. Véanse [Conversación](../luxos/conversation-usage.md), [Activación por voz](../luxos/voice-activation.md) y [Sonido y palmadas](../experiments/sound-sensor.md).
