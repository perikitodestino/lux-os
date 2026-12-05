# Pico Clima

Panel local de temperatura y humedad con Astro, React y un DHT11 conectado a GP16 de una Raspberry Pi Pico WH.

## Arranque en Windows

Con Node.js 24 o superior y pnpm, ejecuta desde esta carpeta:

```powershell
pnpm install --frozen-lockfile
pnpm build
pnpm start
```

Abre http://127.0.0.1:4321. Puedes cerrar la pestaña mientras el servidor siga encendido. Tras reiniciar Windows, vuelve a ejecutar `pnpm start`.

## Pico y mediciones

La Pico se conecta a la red Wi-Fi al encenderse. Sirve una lectura en `http://IP_DE_LA_PICO:8080/dht11`. El PC inicia la consulta, de modo que basta con que los dos dispositivos estén en la misma red y que el router permita que se comuniquen. Tras configurar la Pico, el USB solo hace falta para darle alimentación si no tiene otra fuente.

El servidor registra una lectura cada diez minutos en `data/readings.sqlite`. El servidor comprueba la palanca de GP17 aproximadamente cada segundo y avisa al navegador cuando cambia el estado o llega una lectura nueva. Durante la pausa no solicita mediciones al DHT11. Si una medición falla, vuelve a intentarla a los 30 segundos. El historial se conserva al cerrar el panel y al reiniciar el servidor. No se registran mediciones con el PC apagado.

Si el router cambia la dirección de la Pico, actualiza el campo `ip` en `data/device.json`. El colector vuelve a leer ese archivo al consultar el sensor. Puedes ver la IP asignada por el router en su lista de dispositivos o al reiniciar la Pico con la consola serie conectada.

El programa de la placa está en [pico/main.py](pico/main.py). La placa necesita además `wifi_config.py` con dos variables de texto, `SSID` y `PASSWORD`. El archivo de credenciales vive en la Pico y se configura al instalarla. Para depurar desde Thonny, interrumpe el programa con Ctrl+C en la consola. Reinicia la placa para volver a iniciar el servicio.

`pnpm dev` sirve el frontend en desarrollo y consulta el mismo historial local. `pnpm start` además ejecuta el colector.
