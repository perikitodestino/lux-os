# Chispa al vuelo · Sensor táctil

**Alcance.** Juego web controlado por el sensor táctil del banco Pico 2 W.
**Estado.** Juego desplegado y probado el 12 de diciembre de 2026. Entrada física pendiente.

El juego está en **Sensores → Chispa al vuelo**. Espacio o clic sobre el escenario dan un impulso. El botón Reiniciar y la tecla R comienzan otra partida. El navegador guarda el récord local.

El módulo comparte la alimentación de 3,3 V y GND con la Pico 2 W. SIG va a GP16 (pin físico 21). La prueba inicial usó GP28 y tampoco registró toques. En GP16 la Pico seguía informando nivel bajo y cero toques mientras el usuario midió 3,3 V entre SIG y GND en el módulo en reposo. Falta comparar la tensión en el extremo de GP16 y comprobar el cambio de SIG bajo toque.

Para repetir, copia el árbol de banco conservando las rutas de inputs y sensors. Sigue el [procedimiento del BMP180 y DHT11](bmp180-barometer.md) y añade `--touch` al lanzador. La Pico ejecuta la prueba en RAM. El lector compartido envía el estado y el contador por USB a la Pi 5. El panel los recibe en directo y muestra ambos en la cabecera.

En Playwright se verificaron impulso por teclado y clic, puntuación, colisión y reinicio con récord conservado. Con mensajes simulados se verificó un impulso por toque, sin repetición al mantener ni salto al reconectar. Las dos lecturas de clima siguieron llegando durante el ensayo físico.
