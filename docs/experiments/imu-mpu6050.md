# IMU MPU-6500 en el panel de Lux

**Alcance.** Ensayo en banco del acelerómetro y giroscopio de la placa HW-123E, con la Pico por USB a la Pi 5.
**Estado.** Verificado con el sensor real por USB en la Pi 5. El ensayo queda activo.

## Montaje

Con la Pico sin USB, conecta VCC a 3V3(OUT) (pin físico 36), GND a GND (8), SDA a GP4 (6) y SCL a GP5 (7). Deja libres XDA, XCL, AD0 e INT. Conecta entonces el USB a la Pi 5. Se usa I²C0 a 100 kHz y dirección 0x68.

## Ejecución

Desde la raíz de la instalación de Lux en la Pi, comprueba el puerto en `/dev/serial/by-id/` y el estado de `lux-voice.service`. El ensayo requiere el puerto libre. Si la voz está activa, detén temporalmente su unidad y recupérala al finalizar si la preferencia sigue encendida.

```sh
systemd-run --user --unit=lux-imu --collect --property=RuntimeDirectory=lux-imu \
  /usr/bin/python3 "$PWD/experiments/imu/run_on_pi.py" /dev/serial/by-id/ENLACE_DE_LA_PICO
```

Abre **Sensores → IMU** en el panel. El [programa de la Pico](../../experiments/imu/read_imu.py) muestrea unas diez veces por segundo. El [lector USB](../../experiments/imu/run_on_pi.py) convierte los valores a g y °/s. El panel solicita la última lectura cada 200 ms y borra los valores cuando dejan de llegar. En reposo, la magnitud de la aceleración debe rondar 1 g y la rotación debe estar cerca de 0 °/s. Al girar la placa cambian los ejes de aceleración y aparece velocidad angular durante el giro.

Para terminar usa `systemctl --user stop lux-imu`. El lector intenta reiniciar el programa habitual de la Pico al cerrar. Puedes consultar el registro con `journalctl --user -u lux-imu`.

## Resultados del 7 de diciembre de 2026

- La placa HW-123E está serigrafiada MPU-6050. En la dirección I²C `0x68`, el registro `WHO_AM_I` devolvió `0x70`, el identificador de MPU-6500. El lector admite también MPU-6050 (`0x68` en el registro de identidad) y el panel muestra el modelo detectado. [Mapa de registros de InvenSense](https://www.ic-components.sk/files/5b/MPU-6500.pdf#page=44)
- La Pi sirvió muestras sucesivas marcadas en directo. En cinco muestras iniciales, Z se mantuvo entre 0,991 y 1,002 g.
- Con el montaje quieto según el usuario, se tomaron 98 muestras únicas en diez segundos. Las medias del giroscopio fueron 1,357, 2,716 y 0,836 °/s en X, Y y Z. Se reinició el ensayo con `--gyro-bias 1.35675 2.71569 0.83572` añadido al comando. En otras 98 muestras las medias quedaron en −0,026, −0,022 y +0,026 °/s. Las lecturas individuales quedaron entre −0,372 y +0,317 °/s. Los argumentos se aplican al ensayo actual. Para recrearlo, pásalos de nuevo o mide el sesgo de la sesión. El acelerómetro conserva su lectura original. Queda por registrar un giro controlado.
