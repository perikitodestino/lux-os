# Impeccable aplicado a LuxOS

**Alcance.** Criterios de dirección, revisión y acabado para un panel de robótica de uso frecuente.
**Estado.** Adaptación propia del 16 de diciembre de 2026. Consultada como referencia, sin instalación ni dependencia de ejecución.

La referencia de trabajo es [Impeccable, revisión 637e3ad](https://github.com/pbakaus/impeccable/tree/637e3adaa1adc72a38bbb80c82e1f200f239ceec/skill/reference). Los nombres en inglés sirven para localizar las guías originales. Los criterios de esta página se pueden aplicar directamente, incluso sin acceso al repositorio externo.

## Empezar por la tarea

En el enfoque [Operate](https://github.com/pbakaus/impeccable/blob/637e3adaa1adc72a38bbb80c82e1f200f239ceec/skill/reference/mode-operate.md) importa que una persona encuentre el control, entienda en qué estado está y pueda terminar la tarea. Antes de diseñar una vista, identifica la acción principal, su origen de datos, la confirmación y la salida si falla. Para tomar una foto, importan la fuente, el fotograma y el resultado de la descarga. El movimiento de la cámara todavía está pendiente y queda en segundo plano.

En la revisión inicial del antiguo panel se observaron tres problemas. La retícula fija daba la misma jerarquía a todas las tareas. La etiqueta de disponibilidad podía contradecir la detección de hardware. Un juego se descubría únicamente si el usuario sabía qué sensor lo controlaba. Las soluciones adoptadas se explican en la [arquitectura de información](information-architecture.md).

## Orientar una modificación con Steer

| Criterio | Aplicación concreta |
| --- | --- |
| `bolder` | Dar más presencia al dato que decide una acción. En la gráfica, resaltar una sola barra con su valor y hora. |
| `quieter` | Rebajar los estados rutinarios, el fondo y los controles secundarios. El color de éxito pierde significado si se aplica a todas las filas. |
| `distill` | Quitar controles duplicados y explicaciones del propio diseño. Conservar unidades, dependencia del hardware y causas de bloqueo. |
| `colorize` | Usar menta para continuidad e interacción. Añadir texto a éxito, advertencia y error. Reservar la paleta del juego a su escena. |
| `typeset` | Separar títulos, cifras, etiquetas técnicas y ayuda. Revisar valores negativos, decimales con coma, nombres largos y unidades. |
| `layout` | Alinear bordes y columnas entre bloques relacionados. En el móvil anteponer la tarea al detalle. |
| `animate` | Acompañar la apertura de la búsqueda y el menú con un desplazamiento breve. Evitar animar cada actualización de datos. |
| `delight` | Reutilizar la L con ojos en el robot simulado. Mantener el tono juguetón dentro del juego y las instrucciones operativas claras. |
| `overdrive` | Reservar efectos complejos para una escena que los necesite. La consola debe seguir siendo legible y ligera cuando se usa vídeo. |

## Terminar con Finish

| Criterio | Prueba de salida |
| --- | --- |
| `harden` | Cortar datos en un entorno simulado, restaurarlos y verificar estados caducados. Cancelar un gesto y comprobar que el control queda libre. |
| `clarify` | Leer en voz alta acción, estado y recuperación. «Sin señal» y «Sin comprobar» describen observaciones diferentes. |
| `adapt` | Usar ratón, teclado y ancho de móvil. Mantener rutas, controles, foco y contexto del grupo visible. |
| `optimize` | Compartir consultas, limitar series, evitar trabajo oculto y no descargar el motor del juego en el resumen. Medir en la Pi. |
| `onboard` | La primera visita puede carecer de sensores. Explicar qué falta, qué sí puede utilizarse y dónde se comprueba. |
| `polish` | Revisar el flujo entero. Resolver primero bloqueos y datos engañosos, luego estados, desbordes, recorrido del foco y por último espaciado y acabado. |

## Cómo detectar una recaída

- Al entrecerrar los ojos deben distinguirse la tarea principal y su estado. Si destacan seis rectángulos idénticos, reorganizar la jerarquía.
- Si un panel nuevo necesita una cifra ajena al hardware para resultar atractivo, elegir otra composición. Evitar gráficas simuladas en producción, contadores decorativos, tendencias inventadas y falsa precisión.
- Si se puede cambiar el título por el de cualquier aplicación sin que el resto se resienta, revisar el contenido. El nombre del equipo, una señal concreta o una acción útil aportan más identidad que una nube de adornos.
- Antes de aplicar otra capa de tarjetas, probar una lista, un divisor o una pareja término–valor. La anidación se justifica cuando comunica pertenencia y reduce el esfuerzo de lectura.
- Usar `critique` para ordenar problemas por tarea y `audit` para comprobarlos con evidencia. Anotar entorno, efecto observado y resultado de la corrección. La [lista de revisión](quality-checklist.md) recoge las pruebas de Lux.
