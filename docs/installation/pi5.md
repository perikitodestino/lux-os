# Preparar una Raspberry Pi 5

**Alcance.** Sistema base, fuentes temporales, Whisper, Piper y voz Live.
**Estado.** Receta para Raspberry Pi OS de 64 bits, Debian 13 y Python 3.13.

Configura SSH y verifica la identidad de la Pi. En una instalación nueva prepara herramientas y permisos.

```sh
sudo apt update
sudo apt install git curl build-essential cmake python3-venv python3-serial alsa-utils pipewire pipewire-bin wireplumber ffmpeg rpicam-apps
id -nG
# Si falta dialout, añadir y volver a iniciar sesión
sudo usermod -aG dialout "$USER"
sudo loginctl enable-linger "$USER"
```

El [entorno web](web-environment.md) es compartido. Desde el PC utiliza el procedimiento de [reinstalación](recovery.md). El instalador conserva el inventario de paquetes de Debian en `~/Lux/runtime/system-packages.tsv`. Los requisitos con hashes fijan los paquetes Python para Linux ARM64 y Python 3.13. El entorno de voz utiliza también pyserial 3.5 del sistema. El micrófono de referencia fue `plughw:CARD=Device,DEV=0`. La clave personal se instala con modo 600 en `~/Lux/config/secrets/openai.key`. [Conversación](../luxos/conversation-usage.md).
