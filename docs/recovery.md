# Instalar o recuperar Lux en la Pi 5

## Instalar el firmware RC de la Pico

Con el código ya copiado a la Pi, conecta la Pico WH por USB y busca su puerto en `/dev/serial/by-id/`. El instalador conserva una copia del firmware anterior y coteja los módulos con los archivos del repositorio.

```sh
cd ~/.local/share/lux-os
mkdir -p ~/.config/systemd/user/lux-voice.service.d
printf '[Service]\nEnvironment=LUX_PICO_RC=1\n' > ~/.config/systemd/user/lux-voice.service.d/pico-rc.conf
install -m 644 deploy/lux-drive.service ~/.config/systemd/user/lux-drive.service
systemctl --user daemon-reload
systemctl --user try-restart lux-voice
systemctl --user stop lux-drive
python3 pico/deploy_pico.py /dev/ttyACM0
systemctl --user enable --now lux-drive
```

Usa el puerto real de la Pico si es distinto. El ajuste de la unidad de voz conserva la conversación web y cede el puerto USB al lector de movimiento. Pon el GameSir en búsqueda Bluetooth en modo Android y abre **Movimiento**. Para recuperar el programa del pulsador, detén y deshabilita `lux-drive`, usa `deploy_pico.py PUERTO --restore COPIA/main.py`, retira el archivo `pico-rc.conf` y recarga systemd y la unidad de voz.

## Software de referencia

La instalación de Lux se comprobó en Raspberry Pi OS de 64 bits, basado en Debian 13, con Python 3.13.5 y pyserial 3.5. La captura usa ALSA (`arecord`), la reproducción usa PipeWire (`pw-play`) y WirePlumber, y el arranque usa systemd de usuario. SQLite y FTS5 se usan desde Python. La cámara ya se probó con `rpicam-apps` y el equipo también tiene FFmpeg. Son herramientas independientes que puedes recuperar si vas a hacer esas pruebas.

El repositorio contiene el código de Lux y el instalador de dependencias. El instalador recupera **Whisper.cpp v1.9.6**, el modelo multilingüe **ggml-base**, **Piper 1.9.0** con su entorno Python y la voz **es_ES-sharvard-medium**. Fija el código de Whisper y la revisión de la voz, y comprueba por SHA-256 el modelo de Whisper, la voz y su JSON. Conserva las rutas que usaba Lux antes de la reorganización.

Para recuperar las herramientas de Astro y React en esta misma Pi, consulta el [entorno web](web-environment.md). La conversación no depende de Node.js.

| Componente | Ruta en la Pi |
| --- | --- |
| Código de Lux OS | `~/.local/share/lux-os/` |
| Configuración de módulos | `~/.config/lux-os/config.toml` |
| Whisper | `~/.local/share/lux-stt/whisper.cpp` y `models/ggml-base.bin` dentro de `lux-stt` |
| Piper | `~/.local/share/lux-tts/venv` y `voices/` dentro de `lux-tts` |
| Entorno del servicio de voz | `~/.local/share/lux-os/voice-env`, creado por `deploy/install-dependencies.sh` con `websockets` fijado en `deploy/voice-requirements.txt` |
| Clave y selección opcional de modelo | `~/.config/lux-conversacion/openai.key` y `model` |
| Diálogo y recuerdos | `~/.local/share/lux-conversacion/dialogo.sqlite3` |

## Antes de formatear

Copia fuera de la Pi los directorios `~/.config/lux-os/` y `~/.config/lux-conversacion/`, y el directorio de datos `~/.local/share/lux-conversacion/`. Este último también puede contener la instalación anterior y copias de firmware. Para copiar la memoria SQLite con consistencia, para primero la unidad de Lux. El respaldo que incluya la clave se guarda como archivo privado fuera de Git. Si quieres arrancar con memoria limpia, Lux crea la base al iniciar conversación.

Formatear la tarjeta de la Pi 5 deja el firmware de la Pico en su propia memoria. Solo vuelve a cargar `pico/main.py` si la Pico se ha borrado o si necesitas actualizarlo.

## Instalación en la Pi

1. Instala Raspberry Pi OS de 64 bits. Configura SSH si vas a administrar la Pi desde Windows.
2. Instala los paquetes base y asegúrate de que el usuario pertenezca a `dialout` para acceder al USB serie. Si cambias el grupo, cierra y vuelve a abrir la sesión.

   ```sh
   sudo apt update
   sudo apt install git curl build-essential cmake python3-venv python3-serial alsa-utils pipewire pipewire-bin wireplumber
   id -nG
   sudo usermod -aG dialout "$USER"  # Solo si falta dialout
   ```

3. Coloca el repositorio en `~/.local/share/lux-os`. Puedes clonarlo con acceso al repo privado o enviar un `git archive` desde el PC por SCP y extraerlo en esa ruta. Después prepara las dependencias.

   ```sh
   cd ~/.local/share/lux-os
   bash deploy/install-dependencies.sh
   voice-env/bin/python -m unittest discover -s tests -v
   ```

4. Restaura los datos que hayas guardado. Para una configuración nueva, copia el ejemplo y pon en `pico_port` el enlace que corresponda a tu Pico. Comprueba el nombre del micrófono con `arecord -l`. La instalación actual usa `plughw:CARD=Device,DEV=0`. La clave de OpenAI debe estar en `~/.config/lux-conversacion/openai.key` con modo `600`.

   ```sh
   install -d -m 700 ~/.config/lux-os ~/.config/lux-conversacion
   cp -n config.example.toml ~/.config/lux-os/config.toml
   ls -l /dev/serial/by-id/
   arecord -l
   python3 main.py --list
   ```

   Si hay que reinstalar el firmware de la Pico, hazlo antes de arrancar la conversación. El instalador hace una copia del firmware anterior y verifica el nuevo.

   ```sh
   python3 pico/deploy_pico.py /dev/serial/by-id/EL_ENLACE_DE_TU_PICO
   ```

5. Instala las unidades de Lux y de conversación. Si estás migrando desde la unidad antigua `lux-conversacion.service`, detenla y deshabilítala para liberar el puerto USB y el micrófono. Al migrar desde una versión anterior de `lux-os.service`, detén esa unidad antes de arrancar la nueva unidad de voz.

   ```sh
   install -D -m 644 deploy/lux-os.service ~/.config/systemd/user/lux-os.service
   install -D -m 644 deploy/lux-voice.service ~/.config/systemd/user/lux-voice.service
   sudo loginctl enable-linger "$USER"
   systemctl --user daemon-reload
   systemctl --user enable --now lux-os.service lux-voice.service
   journalctl _SYSTEMD_USER_UNIT=lux-voice.service -b -n 40 --no-pager
   ```

6. Elige el modo y activa la conversación desde **Configuración**. En pulsación mantenida, espera el LED, habla y suelta. En GPT-Live, una pulsación inicia la sesión y otra la cierra. Para probar Piper con una frase propia, usa `python3 main.py --say "Lux listo"`.

Fuentes de los componentes externos. [Whisper.cpp](https://github.com/ggml-org/whisper.cpp/tree/96ec4d9823e9d0211944172da35f9f29134af990) · [Modelo Whisper](https://huggingface.co/ggerganov/whisper.cpp/blob/main/ggml-base.bin) · [Piper 1.9.0](https://pypi.org/project/piper-tts/1.9.0/) · [Voz de Lux](https://huggingface.co/rhasspy/piper-voices/tree/0e65c26a78e9a841beb05f417d0240aca74d38cb/es/es_ES/sharvard/medium)
