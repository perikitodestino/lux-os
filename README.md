# Lux OS

Software de Lux, el robot casero basado en Raspberry Pi 5 y Pico WH. El PC es el puesto de desarrollo y Git registra las versiones que se despliegan en ambas placas.

| Carpeta | Contenido |
| --- | --- |
| `pi5/` | Conversación activa. Grabación, Whisper, diálogo y memoria, Piper y reproducción. |
| `pico/` | Firmware del botón y LED, e instalador que guarda y verifica una copia al desplegar. |
| `deploy/` | Unidad de usuario de systemd que lanza Lux en la Pi 5. |
| `tests/` | Pruebas de regresión de audio, botón y memoria. |
| `experimentos/` | Estación DHT11 y herramienta de voz en Rust. Se lanzan por separado cuando se necesitan. |
| `docs/` | Inventario, instrucciones de conversación y notas de diseño. |

El inventario explica [qué corre hoy y dónde](docs/inventario.md), cómo inspeccionarlo desde la Pi y qué falta para instalar Lux en un segundo robot.

## Flujo de trabajo

1. Los cambios se hacen en este repositorio. Los prototipos que queramos conservar viven en `experimentos/`.
2. Se ejecutan las pruebas y, cuando corresponda, se valida el cambio en el hardware.
3. Se registra el cambio en Git. Conviene dejar anotado el commit desplegado en la Pi 5 y el firmware instalado en la Pico.

Para correr las pruebas desde la raíz en Linux, con Python y pyserial instalados:

```sh
PYTHONPATH=pi5 python3 tests/verificar.py
```

En Windows PowerShell, con pyserial instalado en el Python que ejecuta las pruebas:

```powershell
$env:PYTHONPATH = 'pi5'
python tests/verificar.py
```
