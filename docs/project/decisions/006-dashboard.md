# 006 · Portada híbrida y navegación de LuxOS

**Alcance.** Evolución del panel en Astro, React y TypeScript. Separación de robot, banco de pruebas, juegos y sistema.
**Estado.** Aprobado el 16 de diciembre de 2026.

La portada inicial usaba seis tarjetas de igual importancia. Cada nueva función competía por espacio y los ensayos de banco acababan mezclados con las capacidades estables. Para jugar había que conocer el sensor empleado. Además, una tarjeta podía indicar disponibilidad aun cuando faltara el dispositivo.

Se sustituye esa distribución por un menú lateral, cabecera con búsqueda y una portada que combina estado real y acciones. En escritorio el menú puede contraerse. En móvil se abre a demanda. Cada apartado tiene una URL propia. Las futuras capacidades ya acordadas se identifican con un candado hasta su implementación.

El usuario eligió la referencia visual de Gantry, interfaz en español, modo oscuro, verde menta, símbolo propio y uso puntual de Anime.js. Se mantiene la pila web existente. Los patrones de Impeccable se adaptan en [la guía local](../../design/README.md), sin instalar una habilidad. La referencia orienta las proporciones, mientras que los datos, los nombres y los controles corresponden a Lux.

Si crece el número de módulos, la primera opción es agrupar destinos del mismo ámbito o añadir un catálogo. Un nuevo experimento no requiere otro bloque en la portada.
