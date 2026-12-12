# BMP180 · Barómetro de banco

**Alcance.** Temperatura, presión local y altura relativa en la Pico 2 W (RP2350) con el panel de LuxOS.
**Estado.** Validado el 12 de diciembre de 2026. Ensayo de banco en curso.

| BMP180 | Pico 2 W | Pin físico |
| --- | --- | --- |
| SDA | GP4 · I²C0 | 6 |
| SCL | GP5 · I²C0 | 7 |
| GND | GND | 8 |
| VCC | 3V3 OUT | 36 |

La Pico 2 W respondió por USB como RP2350. En I²C0 a 100 kHz apareció la dirección 0x77 y el registro 0xD0 devolvió 0x55. El [lector MicroPython](../../experiments/pico2w/sensors/bmp180/read_sensor.py) usa los coeficientes del sensor y sobremuestreo 3. La primera trama real entregó 24,1 °C y 1025,27 hPa. Se comprobó el cálculo con el vector de referencia de Bosch (15,0 °C y 699,64 hPa). [Ficha técnica BMP180](https://www.mouser.com/datasheet/2/783/BST-BMP180-DS000-1509579.pdf).

El [lector de la Pi](../../experiments/pico2w/sensors/bmp180/run_on_pi.py) carga el programa en RAM y actualiza cada medio segundo una muestra consultada por **Sensores → BMP180**. Se validó en el navegador la lectura real y que **Poner altura a cero** fija la presión de referencia en esa pestaña. La fórmula da una altura relativa aproximada. Falta comparar el desplazamiento estimado con una diferencia física conocida. El ensayo transmite la última muestra y no guarda un histórico.

## Repetir y cerrar

Copia la carpeta del ensayo a la Pi 5. Identifica el puerto USB de la Pico 2 W según la [guía del banco](../../experiments/pico2w/README.md) antes de abrirlo. Con pyserial instalado, desde esa carpeta y con PORT apuntando al enlace by-id verificado:

§§§sh
systemd-run --user --unit=lux-bmp180 --collect \
  --property=RuntimeDirectory=lux-bmp180 --property=RuntimeDirectoryMode=0700 \
  /usr/bin/python3 -u "$PWD/run_on_pi.py" "$PORT"
§§§

Cuando el usuario cierre el ensayo, detén lux-bmp180 con systemctl --user stop lux-bmp180. El lector finaliza el código en RAM y devuelve la consola. La web vuelve a indicar que no hay lecturas recientes.
