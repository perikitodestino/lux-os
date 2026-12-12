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

En Windows, desde la raíz de Lux, prepara un paquete con el commit que se quiere probar, sin perfiles ni laboratorios. Para una Pi distinta cambia el host y la identidad SSH.

```powershell
git archive --format=tar.gz -o "$env:TEMP\lux-src.tgz" HEAD luxos deploy tests
scp -i "$HOME/.ssh/pi5_ed25519" "$env:TEMP\lux-src.tgz" destino@lux.local:lux-src.tgz
```

En un directorio de trabajo nuevo en la Pi, fuera de la instalación activa:

```sh
mkdir ~/lux-src && cd ~/lux-src
tar xzf ~/lux-src.tgz
bash deploy/pi5/install-dependencies.sh
install -d -m 700 ~/.config/lux-os ~/.config/lux-conversacion
cp -n luxos/pi5/config.example.toml ~/.config/lux-os/config.toml
arecord -l
python3 luxos/pi5/main.py --list
```

El instalador crea el entorno de voz en `~/.local/share/lux-os/voice-env`. Respeta las versiones verificadas de Whisper, su modelo y la voz de Piper. El micrófono de referencia fue `plughw:CARD=Device,DEV=0`. Verifica el identificador real. La clave personal se instala con modo 600 en `~/.config/lux-conversacion/openai.key`. [Configuración de voz](../luxos/conversation-usage.md). Antes de iniciar servicios continúa con [recuperación](recovery.md).
