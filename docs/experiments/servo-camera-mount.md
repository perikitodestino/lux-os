# Servo de plástico y montura para cámara

**Alcance.** Servo de banco alimentado por el hub USB, con una montura de cámara de dos ejes considerada para una prueba posterior.

**Estado.** El servo se movió y se retiró con la calibración pendiente.

## Registro

Se probó un servo de banco con **5 V del hub USB** y masa común con la Pico. El servo se movió al corregir la alimentación, pero las pruebas de centro y recorrido, incluido recolocar la paleta, quedaron sin una calibración repetible. Se retiró ese servo. El soporte de dos ejes y la opción SG92R quedaron como punto de partida para otra prueba. El seguimiento facial y los mandos en el panel forman parte del [trabajo pendiente](../backlog.md).

## Comprobación audible del 10 de diciembre de 2026

El usuario conectó un microservo alimentado con la señal en GP15 y sin paleta. Una prueba puntual en RAM envió pulsos de 1500, 1300, 1700 y 1500 µs a 50 Hz, durante 650 ms en cada posición. La Pico confirmó el fin de la secuencia, desactivó PWM y regresó al firmware habitual. La Pi volvió a recibir telemetría RC. Quedó pendiente la observación audible del usuario.
