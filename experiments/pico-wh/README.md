# Banco de electrónica · Pico WH

**Alcance.** Ensayos de banco con WH (RP2040). El lanzador exige este modelo y rechaza el identificador de la Pico del robot. Antes de usar la WH, aislar el driver y comprobar su arranque anterior.
**Estado.** WH asignada al banco el 19/12/2026. La versión que tenga ahora y su programa residente se comprueban al identificarla. La instalación del 12/12 fue en la Pico 2 W.

> **Cambio del 19/12/2026.** Plataforma Pico 2 W (RP2350), banco Pico WH (RP2040). Las pruebas anteriores conservan la placa original. Verificar identidad y puerto antes de repetirlas.

Comprueba [placa y puerto](../../docs/installation/pico.md) en el host conectado. Ante cualquier duda para y pregunta. Prepara cada ensayo en RAM por defecto. Los ensayos originales de la WH están en [archivo](../../archive/experiments/) y requieren adaptación. No reutilices sus lanzadores ni sus operaciones sobre servicios del robot.

## Requisitos para el lector de banco en la Pi

El [lanzador](sensors/bmp180/run_on_pi.py) comparte el USB del banco entre clima, clima con táctil y sonido. Copiar el árbol `experiments/pico-wh/` preservando rutas a un directorio de ensayo dentro de `~/Lux/experiments/`, separado del software activo. Usar [la guía de clima](../../docs/experiments/bmp180-barometer.md#repetir-y-cerrar) o [la de sonido](../../docs/experiments/sound-sensor.md#repetir-el-ensayo). Una prueba a la vez por puerto.

- Se necesita `/usr/bin/python3` con `python3-serial` y el emparejamiento real del robot en `~/Lux/config/secrets/pico-link.json` con `uid` no vacío. Si falta, parar y recuperar la [configuración verificada](../../docs/installation/recovery.md#qué-necesita-cada-parte). No inventar un UID para saltarse la protección.
- Tras identificar la WH por evidencia independiente, comprobar `/dev/serial/by-id/` y fijar `PORT` a su enlace real. El lanzador excluye el UID del robot antes de abrir serie y vuelve a comprobar `Raspberry Pi Pico W with RP2040` en REPL antes de ejecutar la fuente. La segunda comprobación ya interrumpe el bucle de la placa. Dejar `lux-drive` y el puerto del robot tranquilos.
- El lector espera `RUNTIME_DIRECTORY` proporcionado por la unidad temporal. Con `--touch` carga `inputs/touch/read_touch.py` además de `sensors/bmp180/read_sensor.py`. Con `--sound` usa `sensors/sound/read_sound.py`. Ambos modos parten del lanzador y el fichero base de clima. Las dos opciones se excluyen.

**Lección de cableado.** Al diagnosticar silencio o lecturas incoherentes, comprobar si GND está realmente compartido. La ranura central separa las dos mitades de la protoboard. Un componente que cruza la ranura no une por sí solo sus filas de masa.

Cuando exista código nuevo, agrupa por `sensors/`, `motors/`, `inputs/` o `displays/` y después por componente. Acompáñalo de una [ficha](../../docs/experiments/README.md).

## Histórico de la Pico 2 W antes de su traslado a la plataforma

El 12/12/2026 se instaló desde la Pi 5 el [UF2 oficial ARM](https://micropython.org/download/RPI_PICO2_W/) RPI_PICO2_W-20260824-v1.29.0.uf2 a RP2350 en BOOTSEL. SHA-256 verificado localmente: c49c7ed93eb7eeaaa78436b17bd4329e5d4ccbaebc1e79503ad75e0a29c4530e.

El REPL confirmó Raspberry Pi Pico 2 W with RP2350, ejecutó una prueba en RAM y volvió al prompt tras reiniciar. Sistema de archivos vacío, sin main.py. Wi-Fi y BLE inactivos. Para probar sensores desde la web hace falta el lector específico del ensayo. Mantener el puerto del robot reservado para lux-drive.
