# Arquitectura de información y rutas

**Alcance.** Menú, buscador, ubicación de una función nueva y transición desde el banco a Lux.
**Estado.** Estructura vigente desde el 16 de diciembre de 2026.

## Dónde vive cada cosa

| Grupo | Destino | Qué se hace allí |
| --- | --- | --- |
| Robot | Resumen `/` | Constatar el estado de la Pi, acceder a tareas frecuentes, silenciar una salida disponible y consultar incidencias. |
| Robot | Conversación `/conversation/` | Iniciar, bloquear, terminar o cancelar un turno. El modo y el encendido se eligen en Configuración. |
| Robot | Cámara `/camera/` | Elegir USB o CSI, ver vídeo, hacer una foto y activar reconocimiento compatible. |
| Robot | Audio `/audio/` | Ajustar volumen y silencio, probar los altavoces al 50 % y detener la reproducción, consultar micrófono, altavoces y conector. |
| Robot | Movimiento `/drive/` | Comprobar mando, órdenes y simulación. |
| Robot | Sensores, Navegación, Energía | Reservados. Se muestran bloqueados y carecen de URL interactiva. |
| Laboratorio | Experimentos `/experiments/` | Buscar una prueba temporal, filtrar señales y entrar en su vista. |
| Laboratorio | Reproductor `/player/` | Enviar un MP3 y controlar su reproducción en la Pi con el volumen de Audio. |
| Laboratorio | Juegos `/games/` | Elegir entre juegos de banco y futuros juegos con el robot. El medio de entrada es un atributo del juego. |
| Sistema | Diagnóstico `/system/` | Consultar recursos, servicios y periféricos por separado. |
| Sistema | Configuración `/settings/` | Modificar preferencias persistentes y ver qué confirmó la Pi. |

El enlace antiguo `/sensors/` redirige al catálogo del banco. **Clima** usa `/experiments/climate/` y **Orientación** usa `/experiments/imu/`. **Sonido y palmadas** y **Chispa al vuelo** conservan `/sound/` y `/flight/`. El menú y la ruta de regreso siguen el catálogo aunque la URL sea anterior. Evitar reasignar una URL histórica a un sensor integrado sin revisar los marcadores.

## Añadir algo sin rehacer la portada

1. Decide qué quiere hacer la persona. Medir una IMU suelta pertenece a Experimentos. Usar una estimación integrada de rumbo pertenece a la función del robot que la consuma. Jugar pertenece a Juegos, aunque se fabrique un mando en la protoboard.
2. Crea la página en [pages](../../luxos/web/src/pages/) con el [marco compartido](../../luxos/web/src/layouts/Shell.astro). Reserva React para estado interactivo. Las vistas Astro sencillas pueden usar un script local. Mantén fuera del cliente el acceso al hardware y las credenciales.
3. En el [catálogo](../../luxos/web/src/lib/catalog.ts) elige una colección. En `navigation` se registran secciones principales. Omitir `href` reserva una sección sin enlace. En `experiments` declara equipo, descripción, palabras de búsqueda y un endpoint de lectura. Para otro tipo de respuesta adapta también la detección en [Bench](../../luxos/web/src/components/Bench.tsx). En `games` añade el destino y los controles. Al incorporar el primer juego con el robot sustituye su reserva y agrupa la lista por modalidad.
4. Comprueba el nombre, icono, ruta activa, contador, búsqueda por alias y regreso. Describe las dependencias de banco en la ficha del [índice de experimentos](../experiments/README.md). Abrir un catálogo nunca debe iniciar una partida, escribir firmware o modificar la luz.
5. Si un ensayo se integra en Lux, registra qué lector y placa son ahora los responsables. Conserva su ficha histórica, actualiza el acceso principal y evita mantener dos controles independientes para la misma orden.

El menú, el buscador y las migas de navegación se derivan de la misma colección. El [resumen](../../luxos/web/src/components/Dashboard.tsx) mantiene explícitamente un conjunto pequeño de tareas frecuentes. Una fila nueva en el resumen necesita justificar qué tarea frecuente acorta.
