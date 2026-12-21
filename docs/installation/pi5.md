# Preparar una Raspberry Pi 5

**Alcance.** Sistema base, fuentes temporales, Whisper, Piper y voz Live.
**Estado.** Receta para Raspberry Pi OS de 64 bits, Debian 13 y Python 3.13.

## Primer acceso desde Windows

La Pi actual usa el hostname `lux`, el usuario `destino` y publica `lux.local` en la LAN. El 02/12/2026 se generó la clave dedicada de Windows para Imager y se comprobó SSH en `lux.local` al revisar el ventilador. El 20/12 se verificó que `avahi-daemon` estaba activo. Para una instalación nueva, configura esos valores en Raspberry Pi Imager, habilita SSH y añade la clave pública de Windows `$HOME/.ssh/pi5_ed25519.pub`. Si preparas otra Pi mientras la actual sigue encendida, asigna un hostname distinto hasta el relevo.

```powershell
Test-NetConnection lux.local -Port 22
ssh -o IdentitiesOnly=yes -i "$HOME/.ssh/pi5_ed25519" destino@lux.local hostname
```

Si el nombre falla, coteja la IP asignada por el router y, en la consola de la Pi, comprueba `hostname` y `systemctl is-active avahi-daemon`. Si recibes `Permission denied (publickey)`, comprueba el usuario, que pasas la clave privada con `-i` y que la pública correspondiente figura en `~/.ssh/authorized_keys` del destino. Si cambia la huella del host tras reinstalar, coteja la nueva huella en su consola antes de actualizar la entrada en Windows.

## Paquetes y permisos

En una instalación nueva prepara herramientas y permisos.

```sh
sudo apt update
sudo apt install git curl build-essential cmake python3-venv python3-serial alsa-utils pipewire pipewire-bin wireplumber ffmpeg rpicam-apps
id -nG
# Si falta dialout, añadir y volver a iniciar sesión
sudo usermod -aG dialout "$USER"
sudo loginctl enable-linger "$USER"
```

El [entorno web](web-environment.md) es compartido. Desde el PC utiliza el procedimiento de [reinstalación](recovery.md). El instalador conserva el inventario de paquetes de Debian en `~/Lux/runtime/system-packages.tsv`. Los requisitos con hashes fijan los paquetes Python para Linux ARM64 y Python 3.13. El entorno de voz utiliza también pyserial 3.5 del sistema. El micrófono de referencia fue `plughw:CARD=Device,DEV=0`. La clave personal se instala con modo 600 en `~/Lux/config/secrets/openai.key`. [Conversación](../luxos/conversation-usage.md).
