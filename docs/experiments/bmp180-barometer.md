# BMP180 y DHT11 · Sensores de banco

**Alcance.** Temperatura, humedad, presión y altura relativa. Prueba original en Pico 2 W. Repetición en WH (RP2040).
**Estado.** Validado el 12 de diciembre de 2026. Ambos módulos quedan montados en la protoboard y desconectados eléctricamente.

> **Cambio del 19/12/2026.** Plataforma Pico 2 W (RP2350), banco Pico WH (RP2040). Las pruebas anteriores conservan la placa original. Verificar identidad y puerto antes de repetirlas.

| BMP180 | Pico 2 W | Pin físico |
| --- | --- | --- |
| SDA | GP4 · I²C0 | 6 |
| SCL | GP5 · I²C0 | 7 |
| GND | GND | 8 |
| VCC | 3V3 OUT | 36 |

La Pico 2 W respondió por USB como RP2350. En I²C0 a 100 kHz apareció la dirección 0x77 y el registro 0xD0 devolvió 0x55. El [lector MicroPython](../../experiments/pico-wh/sensors/bmp180/read_sensor.py) usa los coeficientes del sensor y sobremuestreo 3. La primera trama real entregó 24,1 °C y 1025,27 hPa. Se comprobó el cálculo con el vector de referencia de Bosch (15,0 °C y 699,64 hPa). [Ficha técnica BMP180](https://www.mouser.com/datasheet/2/783/BST-BMP180-DS000-1509579.pdf).

El [lector de la Pi](../../experiments/pico-wh/sensors/bmp180/run_on_pi.py) carga el programa en RAM y actualiza cada medio segundo una muestra consultada por **Experimentos → Clima**. Se validó en el navegador la lectura real y que **Poner altura a cero** fija la presión de referencia en esa pestaña. La fórmula da una altura relativa aproximada. Falta comparar el desplazamiento estimado con una diferencia física conocida. El ensayo transmite la última muestra y no guarda un histórico.

## Comparación con DHT11

El usuario añadió el DHT11 con datos en GP21 (pin físico 27). Respondió con 22 °C y 48 % de humedad. En esa primera comprobación el BMP180 no apareció en el escaneo I²C. Volvió a responder después de que el usuario corrigiera su conexión de 3V3. La primera trama conjunta dio 23,1 °C y 1025,58 hPa en el BMP180, y 22 °C y 50 % en el DHT11.

El BMP180 se actualiza aproximadamente cada medio segundo y el DHT11 se consulta cada 2,5 s como mínimo. La web muestra el último valor fresco de cada uno y la diferencia DHT11 menos BMP180. Un error de un sensor deja visible el otro. La comparación entre ambos no mide la exactitud absoluta de sus temperaturas.

El lector también admite el [juego del sensor táctil](touch-flight.md). Con `--touch` sigue enviando GP16 mientras ambos sensores de clima figuran como ausentes.

## Repetir y cerrar

Desde una copia completa de `experiments/pico-wh/` en la Pi, comprueba los [requisitos del banco](../../experiments/pico-wh/README.md#requisitos-para-el-lector-de-banco-en-la-pi). Son necesarios pyserial, el UID del robot emparejado para excluirlo y `PORT` con el enlace `by-id` de la WH previamente identificada. Ejecuta desde la raíz de la copia. Para Chispa añade `--touch` al final. Para `--sound` usa la [unidad de sonido](sound-sensor.md#repetir-el-ensayo) con el lector de clima parado.

```sh
systemd-run --user --unit=lux-bmp180 --collect \
  --property=RuntimeDirectory=lux-bmp180 --property=RuntimeDirectoryMode=0700 \
  /usr/bin/python3 -u "$PWD/sensors/bmp180/run_on_pi.py" "$PORT"
```

Cuando el usuario cierre el ensayo, detén `systemctl --user stop lux-bmp180`. El lector finaliza la prueba de RAM, sale de REPL y solicita un reinicio de MicroPython. El arranque residente puede reanudarse. Mantén el driver aislado. La web vuelve a indicar que no hay lecturas recientes.
