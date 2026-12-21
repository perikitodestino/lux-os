# Verificar un cambio

**Alcance.** Regresiones sin hardware, consistencia de las guías y pruebas de despliegue.
**Estado.** Ejecutar solo las comprobaciones pertinentes al cambio.

Para comprobar las fuentes en la Pi, usa el modo check del [procedimiento](../installation/deployment.md). Desde la raíz de un entorno de desarrollo, para Linux con Python 3.11+, pyserial y el entorno de voz preparado:

```sh
PYTHONPATH=luxos/pi5 ~/Lux/runtime/python/voice/bin/python -m unittest discover -s tests/pi5 -v
PYTHONPATH=luxos/pico python3 -m unittest discover -s tests/pico -v
python3 -B tools/check_docs.py
(cd luxos/web && pnpm install --frozen-lockfile && pnpm check && pnpm build)
```

En Windows usa `python -B tools/check_docs.py` y, para las pruebas de cálculo, `$env:PYTHONPATH='luxos/pico'` seguido de `python -m unittest discover -s tests/pico` en esa sesión. No importes el bucle principal de MicroPython en el host. Las pruebas Python para Linux incluyen casos de systemd y voz con dobles de prueba.

Para las pruebas del panel, con las dependencias de `luxos/web` ya instaladas, ejecuta `node --test tests/web/dashboard.test.mjs` en la raíz y sigue la [revisión de interfaz](../design/quality-checklist.md).

Git detecta espacios y conflictos con `git diff --check`.

Si el cambio toca conversación, comprueba también el [espejo de fuentes](../../character/README.md) con `python character/tools/sync_sources.py --check`. Esta comprobación compara los dos árboles por contenido.

En la Pi sigue [la comprobación de servicios](../installation/services.md). Una muestra guardada, un detector con entradas sintéticas y un modelo con audio simulado son evidencias distintas de una prueba real. Anota el entorno y verifica que el estado de voz, USB y preferencias al salir sea el acordado.

## Comprobación documental

Desde la raíz de un clon o del árbol de trabajo, con Git y Python 3.11 o posterior:

```sh
python -B tools/check_docs.py
python -B -m unittest discover -s tests/tools
```

El [validador](../../tools/check_docs.py) usa las rutas versionadas y las nuevas sin ignorar. Comprueba las cinco líneas iniciales de fichas y README, los índices por tema, enlaces locales y fragmentos de títulos Markdown con `#` o anclas explícitas. Ignora los ejemplos encerrados en bloques de código. Usa enlaces Markdown en línea. El verificador no consulta sitios externos.

En [llms.txt](../../llms.txt) cada documento o recurso se describe una vez tras el marcador. Se incluyen planos, imágenes, plantillas, textos, ajustes, manifiestos, unidades de servicio, políticas de Git y respaldos publicados. Para un formato nuevo actualiza `is_reference` y sus pruebas. Los respaldos ignorados pueden citarse entre comillas de código sin exigir que existan en un clon. La existencia de una ruta LFS no acredita el contenido del archivo.

Las pruebas recrean un repositorio pequeño, cambian títulos, duplican y retiran entradas, añaden ficheros sin registrar y comprueban que se detecta cada caso. Revisar a mano la vigencia de cada afirmación. Para validar los datos reales del personaje y la configuración, seguir el [ensayo sin conexión](../installation/recovery.md#ensayo-sin-conexión).
