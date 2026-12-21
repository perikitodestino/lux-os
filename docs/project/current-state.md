# Estado actual de Lux

**Alcance.** Última evidencia por componente, desde Windows hasta el robot.
**Estado.** Corte técnico del 20/12/2026. Material y comprobaciones actualizados el 21/12. [Actualizar por fecha](operational-memory.md#actualizar-la-memoria-por-fecha). Una edición de documentos no cambia la versión instalada.

## Dónde retomar

1. **Conducción instalada.** [Control físico](../hardware/drivetrain.md#retomar-con-un-solo-cytron) permanente con cuatro sectores, margen de 7° y rampa común. Centrar con botones sueltos y mantener A para conducir. Soltar A para parar. B desarma.
2. **Próxima comprobación.** Medir parada física y verificar rearme con tracción. José Antonio ya confirmó la marcha con Pico 2 W el 19/12.
3. **Acceso a la Pico 2 W.** Wi-Fi comprobado con la RP2350 conectada al PC. El [ensayo del POCO F7 por OTG](../hardware/power.md) corresponde a la WH anterior. El nuevo montaje queda por comprobar. Para archivos persistentes usar [el cliente USB y Wi-Fi](../installation/pico.md) desde Windows o la Pi 5. El mando sigue comunicándose directamente con la Pico 2 W por Bluetooth.

## Última evidencia por componente

| Área | Comprobación y límites |
| --- | --- |
| Pi 5 | Raspberry Pi OS de 64 bits. Última entrega verificada: `20261220-174547-ba9a203bc34d`, cuatro unidades activas. Solo se reinició la web en esa entrega. [Comprobar instalación y servicios](../installation/services.md). |
| Panel | [LuxOS](../../luxos/web/README.md) instalado en la Pi. Rediseño oscuro, navegación lateral, búsqueda, diagnóstico, experimentos y juegos separados. Pausa visual y Astro ClientRouter. Audio prueba los altavoces al 50 %. Laboratorio incluye reproductor temporal. El 18 de diciembre respondieron las 15 rutas desde el PC, incluido el enlace anterior de sensores. [Verificaciones](../design/quality-checklist.md). |
| Pico 2 W (RP2350) | Se cotejaron los seis archivos de flash con Windows por SHA-256 tras reiniciar. El panel Movimiento permite aplicar de 0 a 100 % y avisa por encima del 75 %. Arranca al 50 %. El 19/12 recuperó el GameSir y la telemetría Wi-Fi de la Pi tras reinicio. PWM verificado sin batería y marcha física confirmada después por José Antonio. |
| Movimiento | Cuatro TT sin encoder sobre madera, KAVAN y un Cytron con un canal por lado. [Segundo Cytron recibido y en reserva](decisions/002-dual-cytron.md). El usuario condujo y giró con el GameSir. En las primeras maniobras el PC alimentó por USB la WH. La prueba posterior confirmó conducción con Pico 2 W. En ambos casos el GameSir controló la placa directamente. El [rearme al centrar](../experiments/gamesir-ble-input.md) se probó antes en telemetría. Queda medir la parada física ante pérdida de enlace. |
| Banco | Pico WH (RP2040) asignada desde el 19/12. Las pruebas BMP180, DHT11, Chispa y HW-484 conservan su placa original en las [fichas](../experiments/README.md). La asignación no acredita qué placa está enchufada. [Identificación](../installation/pico.md). |
| Voz | Lecturas del panel del 20 y 21/12. Clásico activo, invocación por nombre, `follow=0` (una respuesta), `pauseMs=5000` (silencio dentro de la intervención), HiTZ Q8, Pocket TTS · Lola y avisos automáticos. [Cómo interpretar los dos tiempos](../luxos/voice-activation.md#comportamiento-vigente). GPT-Live sigue como Legacy. |
| Respaldo del personaje | [Cinco copias verificadas](../../character/README.md#respaldo-en-el-repositorio-privado) del 20/12 en GitHub privado. Estado más reciente del lote a las 17:48 UTC. Completa con recursos de voz de las 14:24 UTC por Git LFS. [Ensayo local](../installation/recovery.md#ensayo-sin-conexión) con ambas y copia integral de configuración de las 17:46 UTC, esta última en Windows. |
| Visión y audio | Durante la migración del 18/12 se comprobó salida USB disponible al 70 %, sin silencio. Sin cámara ni Pico en esa prueba. Se procesó una imagen negra con ambos detectores. Piper generó un WAV y Whisper reconoció la frase con un error al final. No hubo captura de micrófono, emisión por los altavoces ni turnos de pago. [Captura y AGC del 20/12](../experiments/usb-audio-piper.md#captura-ganancia-y-agc), [Brio y YuNet](../experiments/usb-face-tracking.md) y [gestos](../experiments/usb-hand-gestures.md). |

Consulta [los pendientes](backlog.md) para próximos pasos y [la guía de instalación](../installation/recovery.md) para reproducir el entorno.

## Resultados de la agenda del 18 de diciembre

Se incorporaron GPT-Live Legacy, la invocación por «Lux» con activación configurable y continuación por voz, y los selectores persistentes de reconocimiento y síntesis, incluido Kokoro. Experimentos incorporó el control manual de la Govee. Véanse [Conversación](../luxos/conversation-usage.md), [Activación por voz](../luxos/voice-activation.md) y [Sonido y palmadas](../experiments/sound-sensor.md).
