# Lux

**Alcance.** Robot físico, personaje conversacional, software de a bordo y banco de desarrollo.
**Estado.** La plataforma móvil ya rueda con mando. La conversación por voz y el panel web funcionan en la Raspberry Pi 5.

Lux es un proyecto personal de robótica autónoma y un compañero con personalidad propia. La plataforma actual permite aprender y probar la tracción. El objetivo a largo plazo es que Lux perciba el entorno, navegue y tome decisiones por su cuenta. [Visión del proyecto](docs/project/vision.md).

## Qué funciona hoy

| Capacidad | Estado |
| --- | --- |
| **Movimiento** | La Pico 2 W recibe el GameSir por Bluetooth y controla la tracción diferencial. Marcha validada en suelo y telemetría por Wi‑Fi comprobada. [Tracción](docs/hardware/drivetrain.md) |
| **Conversación** | Lux se puede invocar por voz o desde el panel, mantener varios turnos y probar distintos motores de reconocimiento y síntesis. [Conversación](docs/luxos/conversation-usage.md) |
| **Panel** | Astro, React y TypeScript para movimiento, cámara, audio, conversación y laboratorio. Las funciones de cámara dependen del hardware conectado. [Panel web](luxos/web/README.md) |
| **Banco** | La Pico WH queda para pruebas aisladas de sensores y prototipos. [Banco de electrónica](experiments/pico-wh/README.md) |

## Dónde está cada cosa

| Ruta | Contenido |
| --- | --- |
| [luxos/pi5](luxos/pi5/) | Servicios y módulos de audio, conversación, percepción y telemetría en la Pi 5. |
| [luxos/pico](luxos/pico/) | Firmware MicroPython de la Pico 2 W de la plataforma. |
| [luxos/web](luxos/web/) | Aplicación web de LuxOS. |
| [character](character/README.md) | Identidad, fuentes de voz y herramientas para respaldar y recuperar el perfil y la memoria. |
| [hardware](hardware/README.md) | Planos y referencias de montaje. |
| [experiments](docs/experiments/README.md) · [archive](archive/README.md) | Pruebas que se pueden retomar y material histórico fuera del despliegue. |

## Retomar, instalar o recuperar

- [Estado verificado](docs/project/current-state.md) y [trabajo pendiente](docs/project/backlog.md).
- [Reinstalación y recuperación](docs/installation/recovery.md), [despliegue de la Pi](docs/installation/deployment.md) e [identificación y actualización de las Pico](docs/installation/pico.md).
- [Mapa de documentación](docs/README.md), [convenciones de organización](docs/development/organization.md) e [instrucciones para agentes](AGENTS.md).
