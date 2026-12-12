# Sensor de sonido HW-484

**Alcance.** Medición relativa de sonido con el módulo HW-484 V0.2 en el banco Pico 2 W.
**Estado.** Validado el 12 de diciembre de 2026 con lecturas reales en la web. Integración Govee pendiente.

A0 va a GP26 (ADC0), D0 a GP17 y G a tierra común. El [programa de banco](../../experiments/pico2w/sensors/sound/read_sound.py) registra mínimo, máximo y cambios de D0 cada 50 ms. El panel muestra amplitud pico a pico en unidades del ADC.

El lector de la Pi carga el programa en RAM con la opción `--sound` de [run_on_pi.py](../../experiments/pico2w/sensors/bmp180/run_on_pi.py). Usa el servicio temporal lux-sound con RuntimeDirectory=lux-sound. El modo sonido ocupa el USB del banco durante la prueba. Se observaron ventanas de unos 64 000 puntos pico a pico y 16 cambios acumulados de D0 durante 18 segundos. El panel está en Sensores → Sensor de sonido.

El panel permite ajustar el umbral digital de A0. Empieza en 5000 puntos y guarda el valor en el navegador. El contador suma al cruzar el umbral tras más de 200 ms sin muestras por encima. D0 se muestra como referencia. Se verificaron con datos simulados el cambio de umbral, un único conteo para una señal sostenida y la persistencia tras recargar.
