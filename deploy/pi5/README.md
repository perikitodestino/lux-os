# Lux en la Raspberry Pi 5

**Alcance.** Orientación rápida para inspeccionar la instalación desde una sesión SSH.
**Estado.** La raíz operativa es `~/Lux`. Las fuentes y documentación se mantienen en `D:\Lux`.

- `luxos/current` apunta a la versión que se activa al iniciar. Contiene pi5, web, services, tools y manifest.json.
- `character` conserva la memoria SQLite y el perfil personal. `config` contiene preferencias y secretos. Ambos son privados.
- `runtime`, `models` y `assets` separan intérpretes, modelos y recursos.
- `backups` contiene copias verificables y el archivo de la migración. `experiments` se reserva para pruebas aisladas. Los datos propios van en `data`, cachés en `cache` y temporales en `tmp`.
- `tools` da acceso a las utilidades de la versión activa.

```sh
readlink ~/Lux/luxos/current
systemctl --user status lux-{os,web,voice,drive} --no-pager
cd ~/Lux/tools/maintenance
python3 -B audit.py
python3 -B verify.py
python3 -B backup.py report
```

Para cambiar algo, parte de AGENTS.md y docs/installation/deployment.md en el PC. No edites la aplicación activa ni extraigas copias sobre ella.
