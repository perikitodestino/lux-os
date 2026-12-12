# Trabajar en Lux OS

Lux es un proyecto personal de robótica autónoma a medio y largo plazo. Consulta la [visión del proyecto](README.md) al retomar el trabajo. «Coche» y «RC» se refieren a la plataforma móvil y a su etapa de control manual. Al documentar pruebas o proponer cambios, sitúa cada avance dentro del objetivo de autonomía, percepción, iniciativa y personalidad conversacional. Registra las capacidades comprobadas y las previstas según su estado real.

El repositorio de Windows contiene la aplicación de la Raspberry Pi 5, el firmware MicroPython de la Pico y los experimentos de desarrollo. El código de la Pi se despliega desde este repositorio.

## Al empezar un chat

1. Abre el repositorio `D:\Pico\LuxOS` y comprueba la rama, los cambios locales y los últimos commits con `git status --short --branch` y `git log -8 --oneline`. Conserva cualquier cambio del usuario que encuentres.
2. Lee [Estado actual](docs/current-state.md) y [Trabajo pendiente](docs/backlog.md). El primero dice qué se observó y en qué entorno. El segundo recoge el siguiente paso de cada asunto abierto.
3. Lee los documentos relacionados con la tarea. Consulta [Decisiones](docs/decisions.md) antes de reconsiderar una elección y [Hardware y compras](docs/hardware.md) antes de proponer piezas, cortar una base o preparar cableado.

| Tarea | Lectura |
| --- | --- |
| Módulos Python, web o USB de la Pico | [Arquitectura](docs/architecture.md) y [Estado actual](docs/current-state.md) |
| Voz, personalidad, memoria interna o botón | [Uso de conversación](docs/conversation-usage.md), [Trabajo pendiente](docs/backlog.md) y código en `modules/conversation/` |
| Cámara, dashboard o audio desde el PC | [Dashboard](modules/web/README.md), [Entorno web](docs/web-environment.md) y [Mensajes de voz](tools/voice-messenger/README.md) |
| Instalar, actualizar o reconstruir | [Recuperación](docs/recovery.md) y [Entorno web](docs/web-environment.md) |
| Probar un sensor, un servo o un montaje de banco | Busca la ficha en el [índice de experimentos](docs/experiments.md) y consulta [Hardware y compras](docs/hardware.md) |
| Entender un prototipo o una decisión histórica | Busca el tema en el [índice de experimentos](docs/experiments.md) y consulta la guía relacionada cuando haga falta, como [Inventario inicial](docs/inventory.md), [Plan conversacional original](docs/conversation-prototype-plan.md) o [Alternativas de tracción](docs/drivetrain-options.md) |
| Recuperar o guardar contexto entre chats | [Continuidad y Engram](docs/continuity.md) |

Cuando Engram aporte contexto, busca dentro del proyecto `lux-os`. Si Codex se abrió desde otra carpeta, indica el proyecto explícitamente. Lee la nota completa antes de aplicar una decisión y contrasta los detalles que puedan haber cambiado.

## Consultar y registrar experimentos

1. Busca por tema, modelo, alias o pin en `docs/experiments.md`. Por ejemplo, `rg -n -i 'PIR|HC-SR501|GP8' docs/experiments.md` devuelve la fila y el archivo correspondiente sin cargar el índice completo.
2. Lee el título, alcance y estado de las fichas que puedan encajar. En PowerShell puedes usar `Get-Content -Encoding UTF8 -TotalCount 6 -LiteralPath 'docs/experiments/pir-hc-sr501.md'`. Abre la ficha pertinente completa si necesitas sus mediciones, diagnóstico o pasos de reproducción.
3. Si repites una prueba, actualiza su ficha. Para un experimento nuevo, crea un Markdown con nombre en inglés en `docs/experiments/` y añade una fila al índice con el enlace, los términos de búsqueda y una descripción breve. Pon `Alcance` y `Estado` justo después del título para que basten las primeras líneas al consultar.
4. Conserva en la ficha el montaje, pines y alimentación cuando apliquen, las observaciones, el siguiente paso y el enlace al script si existe. Distingue hipótesis y resultados. Si se integra una función, enlaza al módulo y actualiza el estado de Lux.

## Trabajar sobre el código y los dispositivos

- Antes de intervenir en una Pico, identifica la placa conectada y el puerto concreto, tanto en el PC como en la Pi 5. Para configurar, ajustar o desplegar el firmware de Lux, la placa debe ser la **Pico WH (RP2040)** del robot. Para cualquier experimento de banco, debe ser la **Pico 2 W (RP2350)**.
- Si la placa detectada no corresponde a la tarea, detén el trabajo y avisa. Si hay dudas sobre el chip o el puerto, detente y pregunta antes de seguir. Un nombre genérico de puerto serie o el orden de enumeración USB no bastan para identificar la placa. Aplica esta comprobación antes de detener servicios, abrir la consola de la Pico, cargar scripts en RAM o escribir firmware.

- Mantén nombres de archivos, carpetas e identificadores nuevos en inglés. La documentación de proyecto puede estar en español.
- `main.py` carga los módulos Python configurados. Coloca cada capacidad en su módulo y comparte los recursos físicos a través del proceso que los posee. El panel Astro tiene su propio proceso Node. `pico/main.py` es el punto de entrada separado de MicroPython.
- `experiments/` conserva laboratorios y prototipos. `tests/` contiene pruebas que puedes ejecutar sin desplegar. `tools/` contiene utilidades de uso deliberado. Documenta cómo arranca y se comprueba cualquier servicio que vaya a quedar habilitado.
- Consulta el servicio y el equipo que usa una función antes de afirmar que está en producción. Distingue lo que se probó en Windows, lo que está desplegado en la Pi, lo que está grabado en la Pico y lo que se verificó físicamente. Para investigar estado, empieza por lecturas. El puerto USB serie tiene un propietario y abrirlo desde otra herramienta puede interrumpir el botón.
- La conversación tiene un servicio propio (`lux-voice.service`) que ejecuta el modo elegido. El modo y el encendido de Configuración pertenecen al usuario. Si una prueba necesita liberar el USB, consulta antes si el servicio de voz está activo y para solo ese servicio cuando corresponda. Al terminar restáuralo únicamente si estaba activo y la preferencia actual sigue activada. Cambia la preferencia persistente solo por indicación del usuario.
- Respeta los límites de la tarea. Prueba la ruta relevante y deja constancia de la prueba pendiente cuando dependa del hardware. Una propuesta sigue abierta hasta que el usuario la elige. Una compra confirmada puede seguir pendiente de entrega y montaje.
- Mantén claves, credenciales, bases SQLite, conversaciones, audios y copias privadas fuera de Git y de las notas del proyecto. Documenta las rutas o el mecanismo de configuración necesarios para reproducir la instalación.

## Git y actualización de contexto

- Trabaja desde este checkout. Antes de guardar cambios revisa `git diff` y `git diff --check`. Añade al commit los archivos de la tarea de forma explícita. Conserva el trabajo ajeno y evita reescribir el historial.
- Para un cambio de código, ejecuta las comprobaciones pertinentes que documenta el repositorio. Usa un commit con un resumen concreto en inglés y sigue el flujo autorizado para publicar en `origin`. Comprueba qué commit quedó local, cuál llegó al remoto y qué versión se desplegó cuando la tarea incluye esas operaciones.
- Actualiza el documento correspondiente cuando cambie el estado. Registra en **Estado actual** las últimas comprobaciones, en **Decisiones** las elecciones y su motivo, en **Hardware y compras** los cambios de material, y en **Trabajo pendiente** los pasos abiertos o aplazados. Si cambian las dependencias, el arranque o la recuperación, actualiza sus guías.
- Guarda en Engram los hechos duraderos que cuesta recuperar y las tareas que necesitan continuidad. Busca la nota del tema primero, ábrela y actualízala si ya existe. Al cerrar un trabajo importante deja un resumen con resultados, comprobaciones y el siguiente paso. Incluye referencias a Git o a los documentos cuando sean la evidencia.
