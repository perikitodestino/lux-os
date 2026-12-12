# Instalar servicios y cambiar de versión

**Alcance.** Preparación, publicación y retorno de los procesos Linux.
**Estado.** Distribución comprobada el 12 de diciembre de 2026.

Desde `~/lux-src` con dependencias ya instaladas, usa un destino nuevo en el mismo sistema de archivos. [stage.sh](../../deploy/pi5/stage.sh) compila la web, instala dependencias de ejecución y copia solo Python y textos de módulos. No activa servicios ni toca las placas.

```sh
cd ~/lux-src
base="$HOME/.local/share/lux-os"
stage="$HOME/.local/share/lux-stage-$(date +%s)"
PYTHONPATH=luxos/pi5 "$base/voice-env/bin/python" -m unittest discover -s tests/pi5
PYTHONPATH=luxos/pico python3 -m unittest discover -s tests/pico
bash deploy/pi5/stage.sh "$stage"
python3 "$stage/pi5/main.py" --list
```

### Primera instalación

El ejemplo presupone que `$base` ya contiene voice-env y aún no hay pi5 ni web. Verifica la identidad y configura [el puerto](pico.md) antes de habilitar lux-drive. Sin WH omite esa unidad. La condición de lux-voice respeta la preferencia del usuario, apagada de fábrica.

```sh
test ! -e "$base/pi5" && test ! -e "$base/web" && mv "$stage/pi5" "$stage/web" "$base/"
install -d ~/.config/systemd/user
install -m 644 deploy/pi5/lux-*.service deploy/web/lux-web.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now lux-os lux-web lux-voice
# Solo con la WH verificada y configurada
systemctl --user enable --now lux-drive
```

### Actualización y retorno

Registra unidades activas y habilitadas, preferencias y propietario USB. Espera al estado idle y asegúrate de que el robot está parado. Respalda las unidades y ajustes externos en una ubicación privada, incluyendo los drop-ins. Detén solo las unidades afectadas y mueve la instalación completa a una copia fechada fuera de `lux-os`. Conserva el entorno voice-env en la nueva raíz a la misma ruta absoluta. Instala el árbol preparado como `$base` y las nuevas unidades, ejecuta daemon-reload y arranca solo lo que estaba activo y siga permitido. Nunca arranques el antiguo servicio lux-conversacion junto al nuevo.

Si falla, detén los procesos nuevos, aparta el árbol fallido y repón el árbol anterior en su ruta original, unidades y drop-ins incluidos. Recarga systemd y restaura el estado previo respetando los ajustes de usuario. Para la migración del 12 de diciembre, la copia privada está en `~/.local/share/lux-backups/20261212/original/lux-os` y las unidades en `../units` respecto a original. El antiguo pico-rc.conf se integró en lux-voice.service.

### Comprobación

```sh
systemctl --user show lux-{os,voice,web,drive} -p ActiveState -p Result -p NRestarts
curl -fsS localhost:4321/api/settings/conversation
curl -fsS localhost:4321/api/conversation?client=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
curl -fsS localhost:4321/api/drive
curl -fsS localhost:4321/api/status
```

Revisa que la muestra avance y conserva los valores de modo y encendido. La prueba de una API no sustituye al micrófono, altavoces, cámara o motores. [Diagnóstico](../development/troubleshooting.md).
