# GameSir por Bluetooth en la Pico WH

**Alcance** — Validar la entrada directa del GameSir G7 Pro 8K para la etapa RC de Lux. La Pico se alimentó por USB del PC y usó el mismo cable como consola serie.

**Estado** — El 8 de diciembre de 2026 se verificaron A, B, X, Y y el movimiento a la derecha del stick izquierdo en un ensayo en RAM con MicroPython 1.29.0. Después se instaló el firmware RC y se confirmaron lecturas de ambos sticks y órdenes de tracción en la API de la Pi.
> **Cambio del 19/12/2026.** Plataforma Pico 2 W (RP2350), banco Pico WH (RP2040). Las pruebas anteriores conservan la placa original. Verificar identidad y puerto antes de repetirlas.


## Qué se comprobó

- La Pico actuó como central BLE. Detectó el mando en modo búsqueda, abrió una conexión GATT, encontró el servicio HID `0x1812` y activó notificaciones.
- La Pico recibió informes de 10 bytes en el atributo 48 durante esta sesión. El usuario realizó las pulsaciones y el movimiento solicitados mirando el mando. En el sexto byte se observaron cuatro transiciones distintas (`01`, `08`, `10`, `02`), cada una seguida de `00` al soltar. El primer byte partió de `0x80`, alcanzó `0xff` al mover el stick a la derecha y volvió a `0x80` al soltar.
- La primera exploración dejó de responder al imprimir las características. Tras reiniciar físicamente la Pico, la prueba funcionó comparando los UUID dentro del callback y encolando solo valores propios. MicroPython reutiliza los UUID que entrega al callback BLE.
- Al repetir la instalación del firmware, la Pico detectó al mando pero agotó varios plazos al abrir el enlace. Más tarde volvió a `connected` y entregó un informe neutro en la API. Una reconexión observada no confirma que se recupere siempre de forma automática.

## Siguiente comprobación

Una captura de 30 s encontró saltos de `[100, -100, 100, -100]` a `[0, -1, 0, -1]` con el eje horizontal inmóvil y un solo punto de diferencia en el eje vertical. `luxos/pico/drive.py` interpola ahora entre rotación y giro en marcha hasta el 40 % del avance o retroceso normalizado. Se verificó la continuidad de las órdenes en ambos extremos del eje horizontal con todas las posiciones verticales.

`luxos/pico/wheel_output.py` trata la inversión de cada rueda por separado. Reduce la orden a un ritmo inicial de 400 puntos porcentuales por segundo, mantiene cero durante al menos 80 ms y aumenta la orden en sentido contrario. El freno y la pérdida de enlace llevan la salida a cero sin esperar la rampa. La telemetría `wheels` es la salida protegida que muestra la web. `requested` conserva la orden sin procesar. Los tiempos se ajustarán con los TT montados.

Al cambiar el GameSir a modo cable con avance aplicado, el usuario observó que el coche virtual se detuvo. Antes del rearme, reconectar con el stick arriba reanudaba la marcha. Ahora cada conexión exige recibir el stick izquierdo centrado dentro de la zona muerta antes de admitir movimiento. Se comprobó esa lógica con una secuencia simulada de conexiones y lecturas. El panel indica cuándo hay que centrar el stick.

El usuario repitió la prueba con el GameSir físico y confirmó que, tras reconectar con el stick desplazado, el coche virtual permanece parado hasta centrar el stick y moverlo de nuevo. Queda medir el tiempo de detección de pérdida y comprobar la parada con los motores montados.
