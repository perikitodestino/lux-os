# Sensor de sonido HW-484

**Alcance.** Medición relativa de sonido con el módulo HW-484 V0.2 en el banco original Pico 2 W. Para repetirlo se usa la WH.
**Estado.** Validado el 12 de diciembre de 2026 con lecturas reales en la web. Doble palmada y cambio de estado de la Govee H6008 confirmados por la API.

> **Cambio del 19/12/2026.** Plataforma Pico 2 W (RP2350), banco Pico WH (RP2040). Las pruebas anteriores conservan la placa original. Verificar identidad y puerto antes de repetirlas.

El panel incluye un botón manual para alternar la bombilla mediante Govee, aunque el sensor esté desconectado. Consulta el estado antes de enviar una sola orden y muestra la confirmación o el error. El interruptor de palmadas sigue siendo independiente.

A0 va a GP26 (ADC0), D0 a GP17 y G a tierra común. El [programa de banco](../../experiments/pico-wh/sensors/sound/read_sound.py) registra mínimo, máximo y cambios de D0 cada 50 ms. El panel muestra amplitud pico a pico en unidades del ADC.

El lector de la Pi carga el programa en RAM con la opción `--sound` de [run_on_pi.py](../../experiments/pico-wh/sensors/bmp180/run_on_pi.py). Usa el servicio temporal lux-sound con RuntimeDirectory=lux-sound. El modo sonido ocupa el USB del banco durante la prueba. Las primeras medidas se tomaron con A0 y D0 intercambiados. El montaje corregido usa 3V3, A0 en GP26 y D0 en GP17. El panel está en **Experimentos → Sonido y palmadas**.

## Repetir el ensayo

Desde la raíz de una copia de `experiments/pico-wh` en la Pi, verifica [los requisitos del banco](../../experiments/pico-wh/README.md#requisitos-para-el-lector-de-banco-en-la-pi), incluido el UID emparejado del robot. Con el enlace `by-id` de la WH identificado en `PORT` y el puerto libre, arranca la unidad. Las opciones `--sound` y `--touch` se excluyen.

```sh
systemd-run --user --unit=lux-sound --collect \
  --property=RuntimeDirectory=lux-sound --property=RuntimeDirectoryMode=0700 \
  /usr/bin/python3 -u "$PWD/sensors/bmp180/run_on_pi.py" "$PORT" --sound
```

Si se desenchufa la placa o se reinicia la Pi, vuelve a identificar el USB y repite el arranque. El [módulo de la Pi](../../luxos/pi5/modules/sensors/README.md) conserva la configuración y funciona con el navegador cerrado mientras el lector aporta muestras.

## Doble palmada

El umbral inicial de A0 es 5000. El primer panel con un ajuste previo puede importarlo a la Pi. La línea amarilla muestra el umbral y las barras verdes marcan las muestras que lo alcanzan. D0 queda como referencia. Tras más de 200 ms bajo el umbral se puede registrar otro golpe. El detector descarta señales sostenidas y acepta dos pulsos breves separados entre 0,5 y 1,5 s desde el inicio de cada golpe.

El 12 de diciembre de 2026 se recuperó el umbral de 4700. Dos pestañas mostraron los mismos dos golpes y una pareja en modo de prueba. Con el interruptor activo, la siguiente pareja produjo encendido confirmado y la tercera produjo apagado confirmado por Govee. El contador pasó por seis golpes y tres parejas en total. Las pruebas cubren esos gestos y esa distancia de uso, con posibles falsos positivos ante otros ruidos breves.
