# GameSir por Bluetooth en la Pico WH

**Alcance** — Validar la entrada directa del GameSir G7 Pro 8K para la etapa RC de Lux. La Pico se alimentó por USB del PC y usó el mismo cable como consola serie.

**Estado** — El 8 de diciembre de 2026 se verificaron A, B, X, Y y el movimiento a la derecha del stick izquierdo. El ensayo se ejecutó en RAM con MicroPython 1.29.0. No se grabó firmware de conducción.

## Qué se comprobó

- La Pico actuó como central BLE. Detectó el mando en modo búsqueda, abrió una conexión GATT, encontró el servicio HID `0x1812` y activó notificaciones.
- La Pico recibió informes de 10 bytes en el atributo 48 durante esta sesión. El usuario realizó las pulsaciones y el movimiento solicitados mirando el mando. En el sexto byte se observaron cuatro transiciones distintas (`01`, `08`, `10`, `02`), cada una seguida de `00` al soltar. El primer byte partió de `0x80`, alcanzó `0xff` al mover el stick a la derecha y volvió a `0x80` al soltar.
- La primera exploración dejó de responder al imprimir las características. Tras reiniciar físicamente la Pico, la prueba funcionó comparando los UUID dentro del callback y encolando solo valores propios. MicroPython reutiliza los UUID que entrega al callback BLE.

## Siguiente comprobación

Mapear los ejes y botones restantes con pulsaciones etiquetadas individualmente. Comprobar la reconexión tras apagar el mando y cuándo se puede dar el enlace por perdido, antes de conectar la entrada a la tracción.
