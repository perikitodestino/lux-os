# Ultrasonidos y divisor de tensión

**Alcance.** Medición de distancia con Echo en GP16, Trig en GP18 y divisor resistivo.

**Estado.** Se observó respuesta a objetos. El sensor se retiró y queda pendiente caracterizar la precisión.

## Registro

- **Montaje.** `Echo` en **GP16**, `Trig` en **GP18** y alimentación del módulo desde VBUS. El divisor de Eco usó dos resistencias de **10 kΩ** iguales, con unos **2,5 V nominales** a la entrada de la Pico al partir de una salida de 5 V.
- **Observado.** Al acercar la mano la distancia bajaba y seguía el movimiento. Sin la mano se repetían lecturas alrededor de 175–180 cm en una de las orientaciones. A ciertas distancias y ángulos aparecían saltos y «Sin eco válido». Esos datos demuestran una reacción a objetos, con precisión sin caracterizar.
- **Estado.** La prueba se cerró y el sensor y el divisor se retiraron. En una nueva prueba, medir contra una superficie plana a una distancia conocida permite comparar el eco antes de atribuir los saltos a una causa.
