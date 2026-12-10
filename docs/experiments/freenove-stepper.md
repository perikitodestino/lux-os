# Motor paso a paso Freenove con ULN2003

**Alcance.** Una vuelta nominal de banco, con la Pico por USB a la Pi 5.
**Estado.** La Pico confirmó 4096 medios pasos. El usuario vio encenderse los cuatro LED rojos del driver y el eje no se movió.

El 10 de diciembre de 2026 se hizo la prueba con el motor y driver del kit Freenove. IN1, IN2, IN3 e IN4 iban a GP15, GP14, GP13 y GP12, respectivamente. El montaje usaba solo el ULN2003. La alimentación del driver se conectó según el montaje del usuario. Su tensión no se midió desde la Pi.

El [programa de la Pico](../../experiments/stepper/turn_once.py) usa 4 ms por medio paso y pone las cuatro salidas a cero al terminar. Para el 28BYJ-48 del kit, 4096 medios pasos equivalen aproximadamente a una vuelta del eje. [Referencia del 28BYJ-48 y ULN2003](https://docs.circuit.rocks/motors/28byj-48/)

En la Pi, comprueba el puerto en `/dev/serial/by-id/`. Si `lux-drive` está activo, páralo para liberar el puerto y arráncalo de nuevo al terminar. Desde la raíz de la instalación, ejecuta `python3 experiments/stepper/run_on_pi.py /dev/ttyACM0`, sustituyendo el puerto si ha cambiado. El [lector](../../experiments/stepper/run_on_pi.py) ejecuta el programa en RAM y reinicia el firmware habitual al cerrar. La Pico respondió `STEPPER_DONE 4096` y la Pi volvió a recibir telemetría RC tras restaurar `lux-drive`.

Los LED visibles confirman actividad en el driver. A 4 ms por medio paso, el programa activa una o dos entradas por estado y la alternancia puede parecer simultánea. Falta comprobar la alimentación en los bornes del driver, la masa común y el conector del motor. Una prueba lenta de una sola fase cada vez permite cotejar el orden de los LED y observar si alguna bobina atrae el rotor.
