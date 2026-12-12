# Servo de plástico y montura para cámara

**Alcance.** Pruebas de banco de un microservo de plástico y evaluación preliminar para la montura de cámara de dos ejes.

**Estado.** Pruebas cerradas. El microservo queda descartado tras un crujido al forzarlo a mano y pérdida de movimiento. Centro y recorrido sin validar.

## Registro

Se probó un servo de banco con **5 V del hub USB** y masa común con la Pico. El servo se movió al corregir la alimentación, pero las pruebas de centro y recorrido, incluido recolocar la paleta, quedaron sin una calibración repetible. Se retiró ese servo. El soporte de dos ejes y la opción SG92R quedaron como punto de partida para otra prueba. El seguimiento facial y los mandos en el panel forman parte del [trabajo pendiente](../project/backlog.md).

## Comprobación audible del 10 de diciembre de 2026

El usuario conectó un microservo alimentado con la señal en GP15 y sin paleta. Una prueba puntual en RAM envió pulsos de 1500, 1300, 1700 y 1500 µs a 50 Hz, durante 650 ms en cada posición. El usuario oyó tres ruidos breves, compatibles con los cambios de consigna. La respuesta audible no permite determinar el recorrido del eje.

Se repitió la prueba con un barrido de 1500, 1100, 1900 y 1500 µs, a la misma frecuencia y duración por posición. La Pico confirmó fin de secuencia, desactivó PWM y regresó al firmware habitual. La Pi volvió a recibir telemetría RC.

El usuario indicó que la powerboard estaba alimentada por una pila nominal de 9 V que midió 6,9 V. Tras pasar al hub USB y repetir el mismo barrido, dijo que el servo apenas se oyó. Se probó un barrido de 1500, 900, 2100 y 1500 µs, con 500 ms por posición. Se verificaron el fin del programa y la recuperación de la telemetría RC. Quedaron pendientes el recorrido físico y la tensión en el servo bajo carga.

El usuario confirmó que tampoco vio movimiento apreciable tras ampliar el barrido. Indicó que antes había forzado el eje con la mano con el servo desconectado, que oyó un crujido y que después el eje apenas se movía incluso a mano. Los síntomas son compatibles con daño mecánico. La pieza interna afectada quedó sin identificar porque el servo no se abrió. Se dio la prueba por terminada sin repetir el barrido.

Para una futura prueba de la cámara, usar un servo en buen estado y una alimentación comprobada bajo carga. La paleta sirve de referencia visual con la cámara desmontada. Verificar primero que el centro se repite al volver desde ambos lados y luego medir los extremos útiles con PWM, evitando forzar el eje a mano.
