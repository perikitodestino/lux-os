# Identificar y actualizar la Pico

**Alcance.** Selección segura en PC y Pi, instalación y recuperación del firmware de Lux.
**Estado.** Pico WH con MicroPython. [Pico 2 W de banco](../../experiments/pico2w/README.md) instalada con MicroPython 1.29.0.

## Antes de intervenir

En Windows cruza `Get-PnpDevice -PresentOnly`, `Get-CimInstance Win32_SerialPort` y la instancia USB. En Linux contrasta `ls -l /dev/serial/by-id/` con `udevadm info -q property -n /dev/ttyACM0` usando el dispositivo real. Contrasta el identificador estable con la placa previamente identificada y la configuración local. No copies números de serie al repositorio.

Lux requiere Pico WH con RP2040. Banco requiere Pico 2 W con RP2350. Una unidad BOOTSEL puede indicar la familia sin identificar por sí sola el modelo exacto. Si hay desajuste detén el trabajo y avisa. Si hay ambigüedad, pregunta antes de parar servicios, abrir la consola o escribir. Con placa ya identificada y consola autorizada, `import os; print(os.uname().machine)` sirve como segunda comprobación.

## Transferir archivos a la WH · 17 de diciembre de 2026

En Windows, desde la raíz, usar [link.py](../../deploy/pico/link.py) con Python y pyserial. En la Pi 5 el mismo cliente está instalado como `~/.local/bin/lux-pico.py`. Cada equipo busca primero el número de serie emparejado en su propio USB. Si falta, consulta la IP conocida y después intenta descubrimiento por difusión en la LAN. El móvil OTG puede alimentar la placa mientras ambos equipos usan Wi-Fi. Un USB ocupado o una identidad incorrecta detienen la operación. `--wifi` fuerza la red para diagnóstico.

```powershell
.\.venv-pico\Scripts\python.exe deploy/pico/link.py info
.\.venv-pico\Scripts\python.exe deploy/pico/link.py hash transfer.py
```

```sh
python3 ~/.local/bin/lux-pico.py info
python3 ~/.local/bin/lux-pico.py hash transfer.py
```

- Para actualizar, ejecutar `put ruta/al/modulo.py`. Se instala el nombre base en la raíz de la flash. Cada archivo se compila, se verifica con SHA-256, se renombra desde un temporal y se comprueba de nuevo. Máximo 32 KiB por archivo, sujeto a memoria disponible. Guardar la revisión anterior en el PC. Si hay un corte, consultar `hash` antes de repetir. La operación es individual.
- Por red usar `restart` después del último archivo y comprobar `info`. Por USB el cliente interrumpe el bucle y reinicia MicroPython al cerrar incluso en consultas. En Linux pausa y restaura el lector si estaba activo.
- Solo para pruebas puntuales, `run ruta/al/ensayo.py` ejecuta en RAM. Por red la respuesta confirma la aceptación, la salida va a la consola serie. Ejecutar tareas cortas porque comparten el bucle con la telemetría. Un bloqueo requiere recuperar por USB.
- Mantener [boot.py](../../luxos/pico/boot.py), [transfer.py](../../luxos/pico/transfer.py) y las llamadas a start y poll de [main.py](../../luxos/pico/main.py). El instalador de seis módulos requiere reponer aparte las dos credenciales privadas de la placa. Desde el 17 de diciembre el arranque incluye PWM real. Soltar A y desconectar tracción antes del mantenimiento. El servidor rechaza transferencias durante la marcha habilitada y desarma durante la carga. Para reinstalar el lector de la Pi, copiar deploy/pico/link.py a ~/.local/bin/lux-pico.py y conservar la configuración de emparejamiento.

El cliente lee `~/.config/lux-os/pico-link.json` en cada equipo. Contiene uid, host y key. La WH tiene los 32 bytes de la clave en `.transfer-key` y los datos de red en `wifi_config.py` (SSID y PASSWORD). Mantener ambos archivos privados fuera del repositorio. Para recuperar tras un borrado, identificar primero la WH, reponer por USB esos dos archivos privados y las fuentes de arranque junto a la versión de movimiento elegida. La clave binaria corresponde a la decodificación hexadecimal de key. El protocolo UDP 48320 autentica solicitudes y respuestas con HMAC-SHA256, identificador de arranque y secuencia. El contenido circula en claro dentro de la red local.

Se verificaron identificación desde ambos equipos, escritura y lectura de la huella de transfer.py por ambos transportes, ejecución temporal por red observada en la consola USB y reconexión después de reiniciar por Wi-Fi. El PC conserva la copia anterior de main.py en `~/.config/lux-os/wh-main-before-wifi.bak`.

Con la WH alimentada por el POCO mediante OTG, Windows seleccionó Wi-Fi, escribió transfer.py y la Pi obtuvo el mismo SHA-256. La Pi envió una prueba de RAM, recibió su respuesta aleatoria y Windows comprobó la ausencia del archivo en flash. Tras ampliar la espera inicial a unos 21 segundos, se verificó un reinicio remoto y la identificación automática posterior. La ruta USB se verificó en Windows. Queda probarla con el cliente nuevo en Linux cuando la placa vuelva a la Pi.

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
