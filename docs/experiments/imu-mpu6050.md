# IMU MPU-6500 en el panel de Lux

**Alcance.** Ensayo en banco del acelerómetro y giroscopio de la placa HW-123E, con la Pico por USB a la Pi 5. Se evaluó su uso para medir giros del chasis de Lux.
**Estado.** Prueba básica cerrada. La unidad transitoria está detenida, se verificó el retorno del programa habitual de la Pico y la vista sigue desplegada.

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
- Con el montaje quieto según el usuario, se tomaron 98 muestras únicas en diez segundos. Las medias del giroscopio fueron 1,357, 2,716 y 0,836 °/s en X, Y y Z. Se reinició el ensayo con `--gyro-bias 1.35675 2.71569 0.83572`. En otras 98 muestras las medias quedaron en −0,026, −0,022 y +0,026 °/s. Las lecturas individuales quedaron entre −0,372 y +0,317 °/s. Para recrear el ensayo, mide el sesgo de la sesión o vuelve a pasar los argumentos si quieres reproducir esta corrección. El acelerómetro conserva su lectura original.

### Movimiento a mano

Las dos primeras ventanas de diez segundos mostraron giros alternos en Z con la placa casi plana y ladeos en X. El usuario explicó después que trazaba círculos con la mano. En la toma de 20 segundos (196 muestras) hubo una muestra de Y en el límite del rango de aceleración de ±2 g. La rotación de la propia placa y la aceleración de su desplazamiento se mezclaron en esas capturas. Los resúmenes por segundo no conservaron el orden entre los ejes necesario para inferir el trazado.

En una toma posterior con la placa vertical (147 muestras), el movimiento se concentró en los primeros 6–7 segundos. Apareció una repetición aproximada de 2,5 s. Las componentes vertical y horizontal dominante alcanzaron sus máximos casi a la vez. El desfase observado no permitió confirmar un movimiento circular ni distinguir su sentido.

### Giros sobre la mesa

Con la placa plana se capturaron 147 muestras, separadas por unos 102 ms. El movimiento ya había empezado al llegar la primera muestra. La aceleración en Z permaneció cerca de 1 g y el giro predominó en Z. Se integró la velocidad angular en Z con la regla trapezoidal y los tiempos de las muestras, tomando la primera pausa capturada como referencia.

| Tramo | Giro estimado |
| --- | ---: |
| Primer giro | +178° |
| Retroceso corto | −21° |
| Otro giro en el primer sentido | +194° |
| Giro final en sentido contrario | −186° |

El usuario informó de semivueltas a mano, vuelta al centro, giro al otro lado y un toque accidental. Los tramos grandes concuerdan en orden de magnitud con las semivueltas. El retroceso corto quedó registrado y su causa no se pudo atribuir al toque. Los ángulos manuales se hicieron a ojo, de modo que no se pudo medir el error angular. El saldo respecto a la pausa capturada tampoco sirve como error de retorno sin una posición final de referencia confirmada.

### Cierre y uso en Lux

La placa es candidata para estimar giros cortos del chasis. Quedaron comprobados en banco los cambios de sentido y las pausas. Para la fase de chasis, repetir giros fijando la placa y usando marcas físicas, medir la deriva en reposo y cotejar el efecto de los motores. Si se necesita rumbo absoluto, valorar un magnetómetro y medir su respuesta con los motores apagados y encendidos en su ubicación final. La prueba básica no motivó una compra.

Se detuvo `lux-imu`, se comprobó que la API pasó a `offline` y que la Pico volvió a emitir `LUX1 0 0` desde el programa habitual. El panel quedó activo y la voz estaba apagada al cerrar.
