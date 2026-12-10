# Motor paso a paso Freenove con ULN2003

**Alcance.** Vuelta nominal y secuencia de 75° de banco, con la Pico por USB a la Pi 5.
**Estado.** Prueba básica cerrada. Se confirmó giro visible en el segundo intento. El motor queda como material de banco.

El 10 de diciembre de 2026 se hizo la prueba con el motor y driver del kit Freenove. IN1, IN2, IN3 e IN4 iban a GP15, GP14, GP13 y GP12, respectivamente. El montaje usaba solo el ULN2003. La alimentación del driver se conectó según el montaje del usuario. Su tensión no se midió desde la Pi.

El [programa de la Pico](../../experiments/stepper/turn_once.py) usa 4 ms por medio paso y pone las cuatro salidas a cero al terminar. Para el 28BYJ-48 del kit, 4096 medios pasos equivalen aproximadamente a una vuelta del eje. [Referencia del 28BYJ-48 y ULN2003](https://docs.circuit.rocks/motors/28byj-48/)

En la Pi, comprueba el puerto en `/dev/serial/by-id/`. Si `lux-drive` está activo, páralo para liberar el puerto y arráncalo de nuevo al terminar. Desde la raíz de la instalación, ejecuta `python3 experiments/stepper/run_on_pi.py /dev/ttyACM0`, sustituyendo el puerto si ha cambiado. El [lector](../../experiments/stepper/run_on_pi.py) ejecuta el programa en RAM y reinicia el firmware habitual al cerrar. La Pico respondió `STEPPER_DONE 4096` y la Pi volvió a recibir telemetría RC tras restaurar `lux-drive`.

Los LED visibles confirman actividad en el driver. A 4 ms por medio paso, el programa activa una o dos entradas por estado y la alternancia puede parecer simultánea.

En el primer intento, con alimentación desde un hub USB según el usuario, este informó inicialmente que solo había visto los LED. Después aclaró que esperaba oír el motor y que pudo pasar por alto el giro. En la repetición, con un módulo alimentado por una pila de 9 V según el usuario, observó directamente que el eje giró y que era silencioso. La tensión en el driver quedó sin medir y el cambio de alimentación coincidió con el cambio del modo de observación.

Para repetir el movimiento rápido, añade `--sweep` al comando. Ordena +853, −853 y +853 medios pasos, unos 75° nominales por tramo, con 3 ms por paso y pausas de medio segundo. La Pico confirmó `STEPPER_DONE 2559`, volvió al firmware habitual y la Pi recibió telemetría RC nueva.

El usuario consideró baja la fuerza percibida y dejó este motor como experimento. El ángulo real de los tramos de 75°, el par y la tensión bajo carga quedaron sin medir. El resultado del primer intento con el hub sigue siendo incierto. El experimento terminó con las salidas desactivadas y el firmware habitual de la Pico recuperado.
