# Identificar y actualizar la Pico

**Alcance.** Selección segura en PC y Pi, instalación y recuperación del firmware de Lux.
**Estado.** Plataforma Pico 2 W con MicroPython 1.29.0. Banco WH desde el 19/12/2026.

## Antes de intervenir

En Windows cruza `Get-PnpDevice -PresentOnly`, `Get-CimInstance Win32_SerialPort` y la instancia USB. En Linux contrasta `ls -l /dev/serial/by-id/` con `udevadm info -q property -n /dev/ttyACM0` usando el dispositivo real. Contrasta el identificador estable con la placa previamente identificada y la configuración local. No copies números de serie al repositorio.

Lux requiere Pico 2 W con RP2350. Banco requiere WH con RP2040. Una unidad BOOTSEL puede indicar la familia sin identificar por sí sola el modelo exacto. Si hay desajuste detén el trabajo y avisa. Si hay ambigüedad, pregunta antes de parar servicios, abrir la consola o escribir. Con placa ya identificada y consola autorizada, `import os; print(os.uname().machine)` sirve como segunda comprobación.

## Preparar el cliente en Windows

En un clon sin `.venv-pico`, desde la raíz con Python 3.11 o posterior, crea el entorno local. Si ya existe, comprueba su versión antes de reutilizarlo. Estos comandos preparan herramientas y comprueban su ayuda sin abrir puertos.

```powershell
python -m venv .venv-pico
.\.venv-pico\Scripts\python.exe -m pip install pyserial==3.5
.\.venv-pico\Scripts\python.exe -c "import serial; print(serial.VERSION)"
.\.venv-pico\Scripts\python.exe deploy/pico/link.py --help
.\.venv-pico\Scripts\python.exe deploy/pico/deploy_pico.py --help
```

El entorno y el emparejamiento tienen ciclos distintos. El clon no instala la identidad local. Para consultas reales confirma primero placa y puerto, reposo sin tracción y existencia de la configuración de emparejamiento correcta. Las consultas por USB reinician el bucle.

## Transferir archivos a la Pico 2 W · 19 de diciembre de 2026

En Windows, desde la raíz, usar [link.py](../../deploy/pico/link.py) con Python y pyserial. En la Pi 5 el mismo cliente está instalado como `~/.local/bin/lux-pico.py`. Cada equipo busca primero el número de serie emparejado en su propio USB. Si falta, consulta la IP conocida y después intenta descubrimiento por difusión en la LAN. El ensayo de alimentación OTG con el POCO F7 se hizo con la WH. En la RP2350 se confirmó Wi-Fi mientras estaba conectada al PC. Un USB ocupado o una identidad incorrecta detienen la operación. `--wifi` fuerza la red para diagnóstico.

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
- Mantener [boot.py](../../luxos/pico/boot.py), [transfer.py](../../luxos/pico/transfer.py) y las llamadas a start y poll de [main.py](../../luxos/pico/main.py). El instalador de seis módulos requiere reponer aparte las dos credenciales privadas de la placa. Desde el 17 de diciembre el arranque incluye PWM real. Soltar A y desconectar tracción antes del mantenimiento. El servidor rechaza transferencias durante la marcha habilitada y desarma durante la carga. El lector se instala con el [despliegue](deployment.md). Conserva la configuración de emparejamiento.

El cliente usa `~/.config/lux-os/pico-link.json` en Windows y `~/Lux/config/secrets/pico-link.json` en la Pi. Contiene uid, host y key. La Pico 2 W tiene los 32 bytes de la clave en `.transfer-key` y los datos de red en `wifi_config.py` (SSID y PASSWORD). Mantén ambos archivos fuera del seguimiento automático. Su respaldo sigue el alcance de publicación que autorice el propietario. Para recuperar tras un borrado, identificar primero la Pico 2 W, reponer por USB esos dos archivos privados y las fuentes de arranque junto a la versión de movimiento elegida. La clave binaria corresponde a la decodificación hexadecimal de key. El protocolo UDP 48320 autentica solicitudes y respuestas con HMAC-SHA256, identificador de arranque y secuencia. El contenido circula en claro dentro de la red local.

## Histórico de la WH anterior a la migración

Se verificaron identificación desde ambos equipos, escritura y lectura de la huella de transfer.py por ambos transportes, ejecución temporal por red observada en la consola USB y reconexión después de reiniciar por Wi-Fi. El PC conserva la copia anterior de main.py en `~/.config/lux-os/wh-main-before-wifi.bak`.

Con la WH alimentada por el POCO mediante OTG, Windows seleccionó Wi-Fi, escribió transfer.py y la Pi obtuvo el mismo SHA-256. La Pi envió una prueba de RAM, recibió su respuesta aleatoria y Windows comprobó la ausencia del archivo en flash. Tras ampliar la espera inicial a unos 21 segundos, se verificó un reinicio remoto y la identificación automática posterior. La ruta USB se verificó en Windows. Queda probarla con el cliente nuevo en Linux cuando la placa vuelva a la Pi.

## Migración del 19/12/2026

El PC verificó el identificador USB y el modelo por REPL. La RP2350 tenía MicroPython 1.29.0 y la flash de usuario vacía. Se provisionó Wi-Fi, una clave de transferencia nueva y los seis módulos de luxos/pico. Quedó una copia privada del emparejamiento anterior junto al cliente Windows. La WH conserva el antiguo firmware y necesita revisión antes de su primer uso como banco. Evitar conectar ambas al driver.

La Pi 5 usa la identidad nueva en pico-link.json y el puerto by-id previsto con el nuevo identificador en movement.port. Se verificó el transporte Wi-Fi con la placa conectada al PC. Cotejar el enlace USB de Linux la primera vez que se conecte allí. Si el mando anuncia su nombre pero agota el tiempo al conectar, iniciar emparejamiento nuevo y comprobar informes HID reales.

## Movimiento en Linux

Asigna el enlace verificado a `port` en `[movement]` de `~/Lux/config/config.toml`. Un puerto genérico se rechaza. La unidad de voz usa `LUX_PICO_RC=1` para dejarlo libre. [Telemetría](../luxos/protocols/drive.md).

## Actualizar solo cuando proceda

Desde el PC con pyserial y el robot inmovilizado, verifica la identidad del puerto antes de usar el instalador USB. Si el puerto está en la Pi, usa el cliente emparejado para actualizaciones individuales. La entrega de LuxOS no incluye firmware. Identifica y coordina al propietario del puerto antes de interrumpir un lector.

El [instalador](../../deploy/pico/deploy_pico.py) verifica el modelo dentro del REPL como segunda barrera. Copia los archivos preexistentes de su manifiesto a `backups/pico/pico2w/`, escribe temporales y comprueba SHA-256 antes y después del renombrado. No borra Wi-Fi ni archivos extra. La sustitución de varios ficheros puede quedar parcial si se corta la alimentación. `--restore COPIA/main.py` solo repone ese archivo. Para volver a una versión completa usa las seis fuentes de una revisión previamente comprobada con el instalador vigente. Verifica la telemetría y los hashes.

Una reinstalación desde cero requiere MicroPython para Pico 2 W (RPI_PICO2_W). El ensayo BLE de referencia usó 1.29.0. No flashees una placa por el mero hecho de reinstalar la Pi.
