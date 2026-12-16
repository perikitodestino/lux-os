# Mapa de GPIO del chasis RC

**Alcance.** Distribución del robot, pines físicos, masas, dos MDD3A e IMU.
**Estado.** Un MDD3A usado en suelo. Mapa de dos MDD3A aprobado y pendiente de montaje.

## Montaje temporal con un MDD3A · 16 de diciembre de 2026

M1 agrupa el lateral izquierdo y M2 el derecho. M1A → GP10, M1B → GP11, M2A → GP12, M2B → GP13. GND al pin físico 18. Con alimentación USB independiente, 5V0 queda libre. En suelo, José Antonio confirmó avance y retroceso invertidos con giro correcto. El 16 de diciembre se corrigió en la fuente local de floor_control.py la traslación conservando el giro. Para avanzar en recta se prevén M1B y M2A. Pendiente de validar en el montaje.

En el [ensayo de suelo](drivetrain.md#registro), `paired_pwm` alimentó las salidas físicas desde el programa temporal en RAM. El arranque residente sigue dedicado a telemetría. El segundo driver requerirá retirar esta agrupación.

## Distribución con dos MDD3A

Distribución aprobada el 8 de diciembre de 2026 para la Pico WH, con el USB arriba y un MDD3A a cada lado. Los dos bloques de cuatro señales y sus masas quedan enfrentados. Las entradas A y B se indican tal como aparecen en el Cytron. El número de pin físico corresponde al conector de 40 pines de la Pico.

| Rueda | Cytron y canal | Entrada A | Entrada B |
| --- | --- | --- | --- |
| Delantera izquierda | Izquierdo · M1 | GP10 (pin 14) | GP11 (pin 15) |
| Trasera izquierda | Izquierdo · M2 | GP12 (pin 16) | GP13 (pin 17) |
| Delantera derecha | Derecho · M1 | GP21 (pin 27) | GP20 (pin 26) |
| Trasera derecha | Derecho · M2 | GP19 (pin 25) | GP18 (pin 24) |

| Conexión | Señal en la Pico | Pin físico |
| --- | --- | --- |
| GND de control del Cytron izquierdo | GND | 18 |
| GND de control del Cytron derecho | GND | 23 |
| IMU · SDA | GP26 (I²C1 SDA) | 31 |
| IMU · SCL | GP27 (I²C1 SCL) | 32 |
| IMU · GND | GND | 28 |
| IMU · alimentación | 3V3 OUT | 36 |

El mapa está aprobado para el cableado. La prueba física de cada salida y el sentido de cada rueda se comprobarán con los drivers y motores montados.
