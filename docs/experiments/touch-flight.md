# Chispa al vuelo · Sensor táctil

**Alcance.** Juego web controlado por el sensor táctil del banco original Pico 2 W. Para repetirlo se usa la WH.
**Estado.** Juego desplegado y probado el 12 de diciembre de 2026. Entrada física validada por USB tras corregir el cableado.

> **Cambio del 19/12/2026.** Plataforma Pico 2 W (RP2350), banco Pico WH (RP2040). Las pruebas anteriores conservan la placa original. Verificar identidad y puerto antes de repetirlas.

El juego está en **Juegos → Chispa al vuelo**. Espacio o clic sobre el escenario dan un impulso. El botón Reiniciar y la tecla R comienzan otra partida. El navegador guarda el récord local.

El módulo comparte la alimentación de 3,3 V y GND con la Pico 2 W. SIG va a GP16 (pin físico 21). La prueba empezó en GP28 y se trasladó a GP16. El módulo tenía SIG y GND intercambiados. Tras corregirlos, el usuario confirmó que el LED de GP16 se encendía al tocar. Al desconectar la Pico para retirar el BMP180 y el DHT11 del ensayo también se paró el lector USB. Tras volver a arrancarlo en la Pi 5, el contador de GP16 pasó de cero a 193. Los dos sensores de clima siguieron desconectados y el juego quedó publicado.

Para repetir, copia el árbol de banco conservando las rutas de inputs y sensors. Sigue el [procedimiento del BMP180 y DHT11](bmp180-barometer.md) y añade `--touch` al lanzador. La Pico ejecuta la prueba en RAM. El lector compartido envía el estado y el contador por USB a la Pi 5. El panel los recibe en directo y muestra ambos en la cabecera.

En Playwright se verificaron impulso por teclado y clic, puntuación, colisión y reinicio con récord conservado. Con mensajes simulados se verificó un impulso por toque, sin repetición al mantener ni salto al reconectar. Las dos lecturas de clima siguieron llegando durante el ensayo físico.
