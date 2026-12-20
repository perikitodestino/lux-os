# DHT11 y panel de temperatura · Pico Clima

**Alcance.** DHT11 y palanca en la Pico WH, con colector SQLite y panel web en el PC.

**Estado.** Prototipo independiente archivado tras verificar las lecturas y la actualización de la web.
> **Cambio del 19/12/2026.** Plataforma Pico 2 W (RP2350), banco Pico WH (RP2040). Las pruebas anteriores conservan la placa original. Verificar identidad y puerto antes de repetirlas.


## Registro

- **Montaje.** DHT11 con datos en **GP16** y palanca de habilitación en **GP17**. El usuario dejó ON a la izquierda y OFF a la derecha. La Pico WH sirve las lecturas por Wi-Fi. El PC las consulta y registra en SQLite. El panel Astro/React muestra temperatura, humedad e histórico.
- **Observado.** Hubo mediciones reales. La Pico dejó de pedir medidas al DHT11 con la palanca en OFF y retomó el muestreo al volver a ON. El usuario comprobó el cambio casi al momento en la web. El panel recibe eventos del servidor y actualiza la vista sin recargarla.
- **Estado.** Experimento independiente archivado bajo [archive/experiments/pico-climate](../../archive/experiments/pico-climate/README.md). El firmware histórico usaba una WH antes del reparto de placas. Para repetir, verifica el montaje y la WH de banco; el programa original ocupa el arranque de la placa.

## Arranque del experimento en Windows

Con Node.js 24 o superior y pnpm, arranca desde `archive/experiments/pico-climate/` con estos comandos.

```powershell
pnpm install --frozen-lockfile
pnpm build
pnpm start
```

El panel abre en `http://127.0.0.1:4321`. `pnpm start` arranca el panel y el colector. Cerrar la pestaña deja la recogida en marcha mientras siga el proceso. Tras reiniciar Windows se vuelve a iniciar con `pnpm start`. `pnpm dev` sirve el frontend en desarrollo con acceso al mismo historial local.

El [firmware](../../archive/experiments/pico-climate/pico/main.py) usa `wifi_config.py` con `SSID` y `PASSWORD`, configurado localmente en la Pico. Arranca al encender la placa y sirve `/dht11` y `/status` en el puerto `8080`. PC y Pico deben poder comunicarse en la misma red. Una vez instalado, el USB puede quedar solo como fuente de alimentación. Si cambia la IP, actualiza `ip` en el `data/device.json` del experimento. El colector vuelve a leerlo al consultar y la IP también aparece en la consola serie de la Pico al reiniciar. Desde Thonny, Ctrl+C interrumpe el programa y reiniciar la placa vuelve a iniciarlo.

El colector registra una lectura cada diez minutos en `data/readings.sqlite`, comprueba la palanca aproximadamente cada segundo y reintenta una lectura fallida a los 30 segundos. El historial persiste entre arranques. La recogida depende de que el PC esté encendido y el colector en marcha.
