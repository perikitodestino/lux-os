# Lux OS

Lux es un proyecto personal de robótica autónoma a medio y largo plazo. El objetivo es que el robot pueda percibir su entorno, navegar y actuar por sí mismo, tomar decisiones y mostrar iniciativa, con una personalidad propia al conversar.

La plataforma móvil con control manual es la primera etapa del desarrollo físico. Sirve para construir y probar la tracción que luego utilizará la navegación autónoma. El proyecto irá incorporando una cámara para visión con IA, un HAT de IA de 23 TOPS, distintos sensores y componentes de mayor calidad. Estas incorporaciones se plantean por etapas, al ritmo del aprendizaje en electrónica y robótica, la experiencia y el presupuesto disponible.

## Software

Este repositorio reúne la aplicación de Lux para Raspberry Pi 5 y el firmware MicroPython de la Pico WH, que se comunica con la Pi por USB.

```text
main.py                         Arranque y selección de módulos en la Pi
config.example.toml             Configuración que se adapta al equipo
modules/
  conversation/                 Pulsador, turnos, OpenAI y memoria
  listening/                    Grabación ALSA y transcripción Whisper
  playback/                     Reproducción WAV y síntesis Piper
  sensors/                      Espacio para módulos como camera/camera.py
  web/                          Panel Astro, React y TypeScript
pico/
  main.py                       Firmware de la Pico
  deploy_pico.py                Instalación y verificación del firmware
deploy/                         Servicio e instalación de dependencias
tests/                          Pruebas de regresión
experiments/                    Proyectos anteriores y herramientas de desarrollo
docs/                           Instalación, recuperación, arquitectura e inventario
```

- Para retomar el trabajo, abre [AGENTS.md](AGENTS.md), el [estado actual](docs/current-state.md) y el [trabajo pendiente](docs/backlog.md).
- Las [decisiones](docs/decisions.md) explican las elecciones del proyecto, [hardware y compras](docs/hardware.md) recoge piezas, pedidos y montaje, y el [índice de experimentos](docs/experiments.md) enlaza las fichas de pruebas de banco.
- La [guía de recuperación](docs/recovery.md) sirve para reinstalar la Pi. El [inventario inicial](docs/inventory.md) documenta la instalación original y la [arquitectura](docs/architecture.md) explica cómo integrar otro módulo.

## Ejecutar y comprobar

```sh
python3 main.py --config config.example.toml --list
python3 main.py --module conversation
python3 main.py --say "Hola, soy Lux"
python3 main.py --play /ruta/al/audio.wav
python3 -m unittest discover -s tests -v
```

Para las pruebas, ejecuta desde la raíz con Python 3.11 o posterior y pyserial. La conversación en vivo requiere los dispositivos y dependencias de la [guía de recuperación](docs/recovery.md).
