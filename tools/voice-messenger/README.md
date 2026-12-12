# Mensajes de voz para Lux

**Alcance.** Grabadora Windows, envío por SSH y reproducción bajo demanda.
**Estado.** Herramienta independiente. Requiere salida de audio en la Pi.

Desde Windows, pulsa **Grabar**, habla y pulsa **Parar y enviar**. La app envía toda la grabación a los altavoces de la Pi, igual que una nota de voz. Usa el micrófono seleccionado, con prioridad para el BlackShark, y permite **Descartar** antes del envío. Los mensajes pueden durar hasta 60 segundos.

La app conserva el audio en memoria y lo envía por SSH como WAV. Se conecta por defecto a `destino@lux.local` con `~/.ssh/pi5_ed25519`, la clave que ya usa Lux. En la Pi, `luxos/pi5/modules/playback/message.py` reproduce la grabación mediante `pw-play` y elimina su copia temporal. La reproducción usa la salida predeterminada de PipeWire. El envío no pasa por la web ni utiliza Whisper, Piper u OpenAI.

## Instalación en Windows

Desde esta carpeta, en PowerShell:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
.\Launch.cmd
```

En la Pi, el código debe estar en `~/.local/share/lux-os/pi5` y el usuario de SSH necesita acceso a PipeWire. La reproducción de mensajes no requiere una unidad de systemd.
