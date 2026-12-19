# GPIO, LED y Morse

**Alcance.** Pruebas de salida en GP16 y GP20 con el indicador Freenove y un LED externo.

**Estado.** Conmutación y Morse comprobados en banco.
> **Cambio del 19/12/2026.** Plataforma Pico 2 W (RP2350), banco Pico WH (RP2040). Las pruebas anteriores conservan la placa original. Verificar identidad y puerto antes de repetirlas.


## Registro

Se probó encender y apagar **GP16** en la Pico WH y el usuario confirmó que se iluminaba el indicador que esperaba en la placa de pines. Se ejecutó un «hello world» en Morse y se detuvo a petición del usuario. La prueba sirvió para comprobar el GPIO y el flujo de MicroPython y Thonny. GP16 se reutilizó en las pruebas de sensores.

Se ejecutó «HELLO WORLD» en Morse por **GP20** como comprobación del LED verde con **220 Ω** en serie. La Pico confirmó que completó la secuencia y LuxOS volvió a quedar activo. El usuario vio encenderse el indicador GP20 de la Freenove en la primera ejecución. Se repitió la secuencia tras revisar el cableado del LED externo y la Pico volvió a confirmar que la completó. En la tercera ejecución el LED externo parpadeó tras conectar su retorno al GND de la Pico. Antes estaba conectado al GND de la powerboard, que no estaba unido al de la Pico.
