# Continuidad entre chats

Para trabajar en LuxOS en Windows, abre el proyecto `D:\Pico\LuxOS` en Codex. El remoto identifica el proyecto de Engram como `lux-os`. El [AGENTS.md](../AGENTS.md) indica qué documentos leer en función de la tarea.

## Recuperar contexto

1. Lee el estado y los pendientes versionados. Si el chat viene de una tarea concreta, busca ese tema en Engram dentro de `lux-os` y abre los resultados útiles.
2. Comprueba qué parte aplica al código actual, al último despliegue o al material que ha llegado. El historial de Git fecha el código y las decisiones reproducibles. La Pi, la Pico y las observaciones físicas acreditan el estado que dependa de ellas.
3. Si el chat se abrió desde el perfil de Windows, busca explícitamente en `lux-os` para recuperar el mismo proyecto. Una búsqueda de comprobación desde PowerShell es `engram search personalidad --project lux-os`.

Cuando la pregunta sea sobre una prueba, filtra el [índice de experimentos](experiments.md) y empieza por las primeras líneas de la ficha que coincida. Las notas temáticas de Engram pueden enlazar directamente a esa ficha para facilitar el siguiente chat.

## Registrar avances

| Información | Destino |
| --- | --- |
| Estado medido y fecha de comprobación | `docs/current-state.md` |
| Elección confirmada y razón | `docs/decisions.md` |
| Pedido, recepción, mediciones y material | `docs/hardware.md` |
| Montaje, observaciones y reproducción de una prueba de banco | Ficha en `docs/experiments/`, enlazada desde el [índice](experiments.md) |
| Trabajo abierto e incidencias | `docs/backlog.md` |
| Instalación, dependencias, arquitectura | La guía técnica correspondiente |
| Aprendizaje duradero o contexto difícil de reconstruir | Una nota temática en Engram, con referencia al documento, archivo o commit |

Para actualizar una nota, busca por el tema en el proyecto, lee su contenido y conserva los hechos aún válidos. Cambia la nota existente si cubre el mismo asunto. Usa una nueva para un asunto diferente. Guarda hechos que respalden una decisión futura, una condición sorprendente o un siguiente paso importante. Los textos sensibles se quedan fuera de las notas y del repositorio.

## Instalaciones separadas

Engram es la memoria de trabajo de **Codex** y guarda datos en Windows, por defecto en `%USERPROFILE%\.engram`. Al instalarlo se comprobó el transporte MCP y que una observación se recuperaba desde otro proceso. Los hooks del complemento gestionan contexto y sesiones de Codex cuando están aprobados. Para comprobar un problema de arranque, confirma primero que `engram --version` y `jq --version` funcionan en ese entorno y que el proyecto se resuelve como `lux-os`.

Si el hook informa de que la sesión no está registrada, abre un chat nuevo desde el proyecto. El proceso que muestra el estado del servidor local es `engram ps`. La búsqueda manual y estos documentos también permiten retomar el trabajo mientras se comprueba la integración.

La base de conversación de **Lux** vive en la Pi bajo `~/.local/share/lux-conversacion/`. Su recuperación está descrita en [Recuperación](recovery.md). Guardar una nota en Engram permite que Codex retome el trabajo de desarrollo.
