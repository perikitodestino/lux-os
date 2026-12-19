# 001 · Dos placas con funciones distintas

**Alcance.** Propiedad del hardware en PC y Pi 5.
**Estado.** Actualizado el 19 de diciembre de 2026.

La Pico 2 W (RP2350) controla la plataforma, BLE, PWM, telemetría y futuros sensores de navegación. La WH (RP2040) queda para banco. Verificar identidad y puerto también en la Pi 5. Ante duda detenerse y preguntar.

## Histórico sustituido

Aprobado el 12 de diciembre de 2026.

La WH (RP2040) mantiene BLE, movimiento, telemetría y futuros sensores de navegación directa. La Pico 2 W (RP2350) sirve para experimentar sin desmontar el robot ni interrumpir su programa. El host al que estén conectadas no cambia su función. Ante placa equivocada se detiene el trabajo. Si hay duda se pregunta antes de abrir el puerto o detener servicios. [Identificación](../../installation/pico.md).
