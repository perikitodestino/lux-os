# Revisión de una entrega de interfaz

**Alcance.** Verificación visual, funcional y de accesibilidad del panel, con separación entre simulación, servicios y hardware.
**Estado.** Procedimiento y evidencia del rediseño del 16 de diciembre de 2026.

## Antes de publicar

1. Confirmar qué URLs y tareas se conservan. Buscar entradas antiguas en las guías, el catálogo y el menú. Revisar la sección activa y el acceso de regreso.
2. En `luxos/web` ejecutar `pnpm install --frozen-lockfile`, `pnpm check` y `pnpm build`. En la raíz ejecutar `node --test tests/web/dashboard.test.mjs`, `python tools/check_docs.py` y `git diff --check`. Si interviene la voz, comprobar el [espejo del personaje](../../character/README.md).
3. Revisar escritorio amplio, portátil de 1366 × 768, tableta y móvil hasta 320 px. Probar con y sin periféricos, con nombres largos y con reducción de movimiento. Comparar jerarquía y alineaciones con la [referencia](design-system.md).
4. Recorrer con teclado el menú, búsqueda, diálogos, gráficos y formularios. Comprobar cierre, foco de regreso, color, zoom, lectura de estados y zonas táctiles. Una herramienta automática solo cubre parte de estos casos.
5. Con respuestas simuladas comprobar el flujo normal y un fallo por tarea. Prestar atención al arrastre de volumen, silencio rápido, bloqueo de voz, activación de Live, USB frente a CSI, caída de telemetría, referencia de altura y control del juego sin sensor.
6. Preparar una versión aparte en la Pi y cotejar el servicio, el archivo instalado y los estados de entrada. Sustituir solo la web con la voz en reposo y sin maniobra activa. Conservar la versión previa y el procedimiento de [retorno](../installation/services.md). Comprobar desde la LAN después del cambio.

## Evidencia del 16 de diciembre

- Windows y Raspberry Pi 5. Comprobación de Astro y compilación para Node. Las nueve pruebas de [dashboard.test.mjs](../../tests/web/dashboard.test.mjs) cubren cálculos, muestras ausentes, rutas, búsqueda, señal de mando y distinción entre puerto y jack.
- Navegador con API simulada en Windows. Se probaron el envío clásico, bloqueo, cancelación, Live, apagado, control de sonido durante el arrastre, silencio rápido, cuatro órdenes independientes, A y B, pérdida de telemetría, eventos de gestos, reinicio de contador, cambio a CSI, lecturas de banco, umbral y cambio del control de palmadas. Se comprobó recuperación de conexión y retorno del foco.
- El juego se inició desde el navegador y alcanzó un punto con Espacio. Se comprobó pausa al buscar y reinicio. El sensor táctil conserva su [validación física anterior](../experiments/touch-flight.md).
- La Pi permitía comprobar la CPU, temperatura, RAM, disco, red, servicios y el caso de periféricos ausentes. No se repitieron ensayos físicos de micrófono, altavoces, cámara, mando, sensores, luz o ruedas. El estado de la instalación se mantiene en [estado actual](../project/current-state.md).
- La compilación de la Pi se recorrió en Playwright en 13 vistas y 10 tamaños de ventana entre 320 y 1440 px. La revisión de axe-core 4.14.1 con reglas WCAG 2.0 y 2.1 A/AA y buenas prácticas no devolvió infracciones automáticas a 1366 y 390 px en los estados examinados. No equivale a certificar accesibilidad.
- Tras activar el puerto 4321 se comprobó en la LAN que las 13 vistas respondían, el resumen se actualizaba sin recarga y la búsqueda por DHT11 devolvía Clima. Los PID del núcleo, voz y lector de movimiento y los hashes de la configuración y preferencias de voz se mantuvieron. La [captura de referencia](references/overview.webp) corresponde al servidor de prueba de esa misma compilación en la Pi.

## Pausa de las lecturas · 16 de diciembre de 2026

- Windows y Pi 5. Astro comprobó 67 archivos sin avisos ni errores y se compiló en ambos equipos. La décima prueba de Node cubre cancelación, respuesta atrasada, restauración de página y prioridad de la pausa manual.
- En las 13 vistas locales se comprobó navegación en pausa, reanudación y nueva pausa. Configuración conserva la consulta inicial. Con una API simulada se verificó la renovación y el cierre de una sesión Live durante la pausa.
- En la Pi se instaló solo la web. Versión anterior en ~/Lux/backups/migration/20261218-094955-fcd173c2e515/.local/state/lux/backups/web-20261216-pause/web-before. El resto de unidades conservó sus procesos. Desde la LAN la hora de la muestra de CPU se mantuvo fija sin peticiones periódicas y avanzó al pulsar reproducir. Sin desbordamiento horizontal en diez anchos entre 320 y 1366 px.
- El navegador de pruebas mantenía visibles ambas pestañas. Se simuló el evento de visibilidad y el valor de document.hidden sobre la web publicada. Se comprobó la suspensión, la reanudación y la prioridad manual. Sin pruebas físicas de voz, cámara, sensores o movimiento.

## Navegación con ClientRouter · 16 de diciembre de 2026

- Windows y Pi 5. Astro comprobó 68 archivos sin errores ni avisos. Compilación correcta en ambos equipos. Las 11 pruebas de Node incluyen la retirada de scripts y su segunda inicialización.
- En local se probaron búsqueda por DHT11 con Intro, Atrás, Adelante, menú compacto, pausa manual, menú móvil, reentrada en Chispa y retirada de consultas del banco. Una sesión Live simulada emitió la cancelación al abandonar Conversación. Sin pruebas físicas de voz, cámara, sensores o motores.
- En la Pi se comprobaron las 13 rutas antes de publicar y se conservó la versión previa en ~/Lux/backups/migration/20261218-094955-fcd173c2e515/.local/state/lux/backups/web-20261216-router/web-before. Solo se reinició lux-web. En la LAN se hicieron 17 cambios de sección desde Audio sin sustituir la cabecera ni registrar errores de página. Al volver al resumen se recuperó la gráfica y cesaron las consultas de la IMU.

## Estabilidad al volver de Chispa · 16 de diciembre de 2026

- Antes del ajuste, en la Pi a 1366 × 768 se midió un salto horizontal de 174 px en el botón de pausa al entrar en Resumen desde el juego. Al posar el puntero sobre Resumen medio segundo y pulsar, el navegador recibió dos copias del HTML. Tras el ajuste se recibió una sola. No se pudo atribuir toda la demora percibida a una única causa.
- En la web publicada se recorrieron las 13 vistas mediante 18 cambios internos, incluidos dos retornos desde el juego en marcha. Se observó una única carga de documento, 18 eventos astro:after-swap, la misma cabecera, el mismo inicio del contenido y cero errores de página. EventSource pasó de una conexión en el juego a cero al salir. En móvil se verificaron buscador, Atrás, Adelante, menú y conservación de pausa. En 17 anchos de 320 a 1920 px se compararon juego, resumen, sonido y diagnóstico sin desplazamiento del botón ni desbordamiento horizontal.
- Cinco vueltas adicionales al Resumen desde el juego dieron entre 50 y 56 ms desde el clic hasta astro:page-load. Antes se midieron entre 32 y 58 ms. La muestra no demuestra una mejora general de latencia. El evento no mide cuándo termina la hidratación. Se verificó la navegación sin ensayos físicos ni turnos de voz. Solo se sustituyó el panel y se conservó la versión anterior en ~/Lux/backups/migration/20261218-094955-fcd173c2e515/.local/state/lux/backups/web-20261216-stable-nav/web-before.

## 18 de diciembre de 2026 · Altavoces

La [prueba de Audio](../../luxos/web/README.md#speaker-test) se desplegó en la Pi 5. Astro y compilación correctos. En una salida virtual de PipeWire se verificó la secuencia 73 % silenciado → 50 % audible → 73 % silenciado al parar. La Unitek permaneció al 70 % durante esa comprobación. Después el usuario oyó la canción en el equipo físico. Queda por verificar en la tarjeta real la restauración al terminar el tema completo.

## 20 de diciembre de 2026 · Menú de voces

En Windows, con la API simulada, se comprobó la apertura lateral de Piper, Kitten y Kokoro entre 320 y 1920 px, el cruce en diagonal hacia la última voz, el cierre al salir y la navegación con flechas y Escape. Se verificaron la selección táctil en móvil emulado, las marcas de grupo y voz y la conservación del valor anterior si falla el guardado. Recorrer grupos no envió cambios. Elegir otra voz envió una sola petición por selección.
