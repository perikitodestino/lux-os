# Identificar y actualizar la Pico

**Alcance.** Selección segura en PC y Pi, instalación y recuperación del firmware de Lux.
**Estado.** Pico WH con MicroPython. [Pico 2 W de banco](../../experiments/pico2w/README.md) instalada con MicroPython 1.29.0.

## Antes de intervenir

En Windows cruza `Get-PnpDevice -PresentOnly`, `Get-CimInstance Win32_SerialPort` y la instancia USB. En Linux contrasta `ls -l /dev/serial/by-id/` con `udevadm info -q property -n /dev/ttyACM0` usando el dispositivo real. Contrasta el identificador estable con la placa previamente identificada y la configuración local. No copies números de serie al repositorio.

Lux requiere Pico WH con RP2040. Banco requiere Pico 2 W con RP2350. Una unidad BOOTSEL puede indicar la familia sin identificar por sí sola el modelo exacto. Si hay desajuste detén el trabajo y avisa. Si hay ambigüedad, pregunta antes de parar servicios, abrir la consola o escribir. Con placa ya identificada y consola autorizada, `import os; print(os.uname().machine)` sirve como segunda comprobación.

## Movimiento en Linux

Asigna el enlace verificado a `port` en `[movement]` de `~/.config/lux-os/config.toml`. El lector admite el antiguo `modules.conversation.pico_port` si es un enlace by-id y falta el nuevo ajuste. Un puerto genérico se rechaza. La unidad de voz usa `LUX_PICO_RC=1` para dejarlo libre. [Telemetría](../luxos/protocols/drive.md).

## Actualizar solo cuando proceda

Desde `~/lux-src` en la Pi con pyserial y el robot inmovilizado, confirma que `PORT` corresponde a la WH y que el lector es el único propietario. Si hay otro propietario, investiga antes de seguir.

```sh
(
  set -eu
  : "${PORT:?Falta el enlace by-id verificado de la WH}"
  if systemctl --user is-active --quiet lux-drive; then
    systemctl --user stop lux-drive
    trap 'systemctl --user start lux-drive' EXIT
  fi
  python3 deploy/pico/deploy_pico.py "$PORT"
)
```

El [instalador](../../deploy/pico/deploy_pico.py) verifica el modelo dentro del REPL como segunda barrera. Copia los archivos preexistentes de su manifiesto a `~/.local/share/lux-conversacion/backups/`, escribe temporales y comprueba SHA-256 antes y después del renombrado. No borra Wi-Fi ni archivos extra. La sustitución de varios ficheros puede quedar parcial si se corta la alimentación. `--restore COPIA/main.py` solo repone ese archivo. Para volver a una versión completa usa las cuatro fuentes de una revisión previamente comprobada con el instalador vigente. Verifica la telemetría y los hashes.

Una reinstalación desde cero requiere MicroPython para Pico W, no el UF2 de Pico 2 W. El ensayo BLE de referencia usó 1.29.0. No flashees una placa por el mero hecho de reinstalar la Pi.
