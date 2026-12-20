# Banco de electrónica · Pico WH

**Alcance.** Ensayos de banco con WH (RP2040). El lanzador exige este modelo y rechaza el identificador de la Pico del robot. Antes de usar la WH, aislar el driver y comprobar su arranque anterior.
**Estado.** MicroPython estable 1.29.0 instalado el 12 de diciembre de 2026 desde la Pi 5.

> **Cambio del 19/12/2026.** Plataforma Pico 2 W (RP2350), banco Pico WH (RP2040). Las pruebas anteriores conservan la placa original. Verificar identidad y puerto antes de repetirlas.

Comprueba [placa y puerto](../../docs/installation/pico.md) en el host conectado. Ante cualquier duda para y pregunta. Prepara cada ensayo en RAM por defecto. Los ensayos originales de la WH están en [archivo](../../archive/experiments/) y requieren adaptación. No reutilices sus lanzadores ni sus operaciones sobre servicios del robot.

Cuando exista código nuevo, agrupa por `sensors/`, `motors/`, `inputs/` o `displays/` y después por componente. Acompáñalo de una [ficha](../../docs/experiments/README.md).

## Histórico de la Pico 2 W antes de su traslado a la plataforma

Se copió el [UF2 oficial ARM](https://micropython.org/download/RPI_PICO2_W/) RPI_PICO2_W-20260824-v1.29.0.uf2 a RP2350 en BOOTSEL. SHA-256 verificado localmente: c49c7ed93eb7eeaaa78436b17bd4329e5d4ccbaebc1e79503ad75e0a29c4530e.

El REPL confirmó Raspberry Pi Pico 2 W with RP2350, ejecutó una prueba en RAM y volvió al prompt tras reiniciar. Sistema de archivos vacío, sin main.py. Wi-Fi y BLE inactivos. Para probar sensores desde la web hace falta el lector específico del ensayo. Mantener el puerto del robot reservado para lux-drive.
