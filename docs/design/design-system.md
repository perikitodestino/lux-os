# Identidad y sistema visual

**Alcance.** Referencia Gantry, símbolo propio, tipografía, colores, jerarquía, tarjetas y adaptación a pantallas pequeñas.
**Estado.** Base oscura en español, aprobada el 16 de diciembre de 2026.

## Referencia y adaptación

La referencia elegida fue la segunda descarga de Gantry, imagen de 1600 × 1200, archivo `317ae278a5905b7685aaed540b7206e7.webp`, SHA-256 `bbe2486736eac5f58d20dd4823d80c78eaee39f16476643f7155c767483a3713`. La composición interior mide aproximadamente 1440 × 1024. El margen exterior de la presentación se aprovecha ahora como espacio de trabajo. El original de terceros queda fuera del repositorio. La [captura de LuxOS](references/overview.webp) sirve para comparar cambios sin depender de Descargas.

- Columna lateral oscura con marca, equipo, grupos, almacenamiento y control de plegado. El nombre del equipo lleva al diagnóstico. El elemento seleccionado tiene un fondo gris claro respecto a su entorno.
- Superficie principal ligeramente más clara con esquinas grandes. Cabecera alineada a la izquierda con ruta, título y contexto. A la derecha, buscador, estado de dispositivos y acción principal cuando toca.
- En escritorio la portada dedica aproximadamente tres quintas partes a la gráfica y el resto a cuatro indicadores. Debajo se alinean accesos rápidos y mapa de actividad. Las barras grises muestran el contexto. Una muestra en menta identifica la lectura inspeccionada.
- La personalidad se reconoce en la [L con dos ojos](../../luxos/web/public/lux.svg), que también aparece en la pestaña y en la simulación de movimiento. Se conserva el arte propio de Chispa dentro de su escenario.

## Reglas de composición

Los valores exactos viven en [global.css](../../luxos/web/src/styles/global.css), [shell.css](../../luxos/web/src/styles/shell.css) y [overview.css](../../luxos/web/src/styles/overview.css). Al cambiar la paleta, ajustar primero los tokens y volver a revisar contraste y estados.

| Decisión | Aplicación |
| --- | --- |
| Superficies | Fondo exterior `#0a0a0a`, lienzo `#111`, panel `#191919`, grupo interior `#222`. Diferenciar planos con luminancia, borde fino y espacio. |
| Acento | Menta `#2ddb91` con texto oscuro para la acción principal. Menta clara para texto sobre verde oscuro. Ámbar y rojo identifican atención o fallo con texto explícito. |
| Tipografía | Geist variable para lectura y Geist Mono para rótulos breves, ejes y datos técnicos. Archivos locales de Fontsource. Cifras tabulares donde cambian valores. |
| Ritmo | Espacio normal entre paneles de 16 px. Radio exterior 22 px e interior 13 px. Márgenes fluidos. Agrupar controles que cambian juntos. |
| Controles | Botones redondeados, interruptor para un estado binario, radio para modos excluyentes, enlace para cambiar de vista. Iconos Lucide de trazo uniforme. |
| Gráficas | Unidades visibles, instante y valor consultables. Distinguir hueco, cero y máximo. Las escalas relativas se describen en el [manual](../../luxos/web/README.md). |

Una tarjeta puede contener otra cuando el interior identifica un grupo manipulable, una serie o una elección, como cada modo de voz. Para una lista de estados, preferir una superficie con filas y separadores. Una etiqueta suelta, una línea de ayuda o un icono decorativo rara vez justifican otra caja.

A partir del ancho disponible, prioriza el flujo central. En portátil se reduce el espacio vertical antes que las zonas de pulsación. Hasta 1040 px el menú pasa a un cajón. Hasta 760 px se apila la portada con los accesos rápidos después de la gráfica. El desplazamiento vertical de una página útil es preferible a recortar datos o acciones.
