# Interacción, estados y accesibilidad

**Alcance.** Significado de las señales, foco, teclado, recuperación, animación y operaciones físicas del panel.
**Estado.** Contrato de interacción desde el 16 de diciembre de 2026.

## Qué puede afirmar la interfaz

| Evidencia | Interpretación y comportamiento |
| --- | --- |
| La API de resumen responde | El panel está en línea. Las cuatro unidades y los periféricos tienen estados independientes. |
| Se pierde la consulta | Retirar indicadores de éxito afectados, mostrar la pérdida de conexión y reintentar sin recargar la página. |
| Dispositivo ausente | Mantener acceso a la vista que permite diagnosticarlo. Inhabilitar acciones sin respaldo, como fotografiar sin vídeo. |
| Puerto de sonido detectado y jack desconocido | Mostrar «Puerto disponible». El adaptador puede carecer de detección de inserción. Conservar los controles compatibles. |
| Voz activa y sin tarjeta de sonido | Mostrar el servicio activo y explicar qué falta al abrir Conversación. No iniciar un turno desde la portada. |
| Dispositivo MicroPython por USB | Mostrar la presencia de USB. El estado del GameSir se deduce de la telemetría de movimiento. Para identificar una placa rigen las instrucciones de AGENTS.md. |
| Orden de rueda igual a cero | Es un valor legítimo con telemetría reciente. Cuando caduca, usar raya y retirar la animación de avance. |
| Función de futuro | Candado, nombre y control inerte. Fuera de la búsqueda hasta tener un destino real. |

Distingue siempre la orden, la aceptación por la Pi y el resultado físico observado. Una respuesta HTTP satisfactoria puede probar el cambio de preferencia. Para verificar sonido, tracción o reconocimiento se requiere el montaje correspondiente.

## Entrada y salida

- Conservar enlaces reales, un título principal por vista y foco visible. El primer enlace de teclado permite saltar al contenido. Los rótulos del estado deben entenderse sin color ni puntero.
- Ctrl + K o ⌘ K abre la búsqueda. Se admiten varias palabras, mayúsculas y consultas sin tilde. Las flechas eligen, Intro abre y Escape cierra incluso con texto escrito. El foco vuelve al control de origen. El menú móvil utiliza un diálogo nativo.
- En la portada, las flechas, Inicio y Fin permiten recorrer los gráficos. El valor accesible debe incluir la hora, unidad o ausencia de muestra. Evitar anunciar cada fotograma o cada muestra a los lectores de pantalla.
- En el modo clásico, una pulsación inicia captura, soltar envía y deslizar hacia arriba bloquea. También existe **Grabar sin mantener** con envío y cancelación. Conservar la renovación y propiedad del turno. En Live comprobar inicio y final. Ver [guía de voz](../luxos/conversation-usage.md).
- Durante un arrastre de volumen o umbral, separar el valor que edita la persona del que devuelve el servidor. Las respuestas antiguas no deben mover el deslizador.
- En Chispa, la búsqueda o el menú pausan el vuelo. Un diálogo o control con foco conserva sus pulsaciones. Un nuevo enlace al sensor establece la línea base de toques.
- La preferencia de movimiento reducido suprime las transiciones de apertura y los efectos decorativos. La simulación y el juego conservan el movimiento imprescindible para interpretar una orden o jugar.

## Navegación entre secciones

Desde el 16 de diciembre de 2026 [Shell.astro](../../luxos/web/src/layouts/Shell.astro) usa [ClientRouter de Astro](https://docs.astro.build/en/reference/modules/astro-transitions/). Los enlaces internos cambian el contenido sin recargar el documento y sin fundidos ni desplazamientos. Se conserva la isla de navegación con sus nuevas propiedades por ruta. Los diálogos se cierran antes del intercambio. Si modificas la URL de una vista, conserva `history.state` para que Atrás y Adelante sigan funcionando.

- Las páginas SSR llevan Cache-Control con no-store. En astro.config.mjs la precarga automática de HTML está desactivada porque al pasar el ratón y pulsar se descargaba dos veces. El enrutador sigue activo. Mantén en la hoja común el espacio de la barra de desplazamiento y la altura de cabecera. Sitúa las acciones exclusivas de una página antes del grupo fijo de búsqueda, pausa y campana.
- Mantén los enlaces HTML normales. El buscador activa el enlace seleccionado también con Intro. La portada elige el historial completo y las otras vistas usan el resumen, sea cual sea el punto de entrada.
- En React, libera recursos al desmontar cada isla. En scripts de página usa [onPage](../../luxos/web/src/lib/page.ts) con un selector exclusivo de la vista. Crea el estado en `astro:page-load` y devuelve la función de limpieza. Vincula los eventos globales a la señal de cada visita para quitarlos en `astro:before-swap`. Consulta el [ciclo de navegación](https://docs.astro.build/en/guides/view-transitions/#lifecycle-events).
- Comprueba entrada directa, salida y segunda visita desde otra sección. Verifica que desaparezcan las consultas anteriores y que volver no duplique lecturas, canales de eventos ni controles de teclado.

## Pausa del panel

Desde el 16 de diciembre de 2026 hay un único botón entre la búsqueda y la campana. Al detener las lecturas muestra el símbolo de reproducción en ámbar y «Datos en pausa». La pausa manual se guarda en la sesión de la pestaña. La automática responde a la visibilidad del documento, también al minimizar. Al volver se pide una muestra actual solo si no había pausa manual. Las demás pestañas y el muestreo de la Pi siguen su curso.

- El panel conserva la última lectura visible. Una ruta nueva puede recibir datos iniciales del servidor o quedar sin muestras hasta reanudar. Las órdenes explícitas y la lectura inicial de ajustes siguen disponibles.
- Se suspenden las consultas visuales, la simulación de ruedas y los flujos de vídeo, detección y tacto de la pestaña. En Chispa se necesita otro toque para continuar. Pausar la pantalla nunca envía una orden de freno ni apaga el detector de palmadas.
- Se conserva la renovación y el control de cierre de un turno de voz en curso. Para iniciar otro hay que reanudar la vista. Al abandonar la página sigue aplicándose la política de cierre del turno.
- Para nuevas lecturas periódicas usa la suscripción compartida de React o `pollUpdates` en [updates.ts](../../luxos/web/src/lib/updates.ts). Para flujos usa `whileUpdating` y libera recursos al abortar la señal. Descarta las respuestas tardías.

## Coste y privacidad

Compartir suscripciones entre islas mediante [observe.ts](../../luxos/web/src/lib/observe.ts). Proteger solicitudes con tiempo límite y limpiar temporizadores y conexiones al salir. Pausar la consulta visual en segundo plano cuando la tarea lo permita. Una sesión de voz abierta tiene su propia lógica de renovación.

No enviar secretos, registros privados, recuerdos del personaje ni imágenes de cámara a la portada o a la documentación. Las fuentes tipográficas y el símbolo se sirven desde la Pi. Para ensayos de botones que cambian el mundo físico o consumen saldo usar respuestas simuladas en el entorno local y documentar su alcance.
