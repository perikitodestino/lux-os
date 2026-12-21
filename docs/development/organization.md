# Cómo organizar y documentar Lux

**Alcance.** Criterios para ubicar código, planos, pruebas y memoria técnica durante el crecimiento del robot.
**Estado.** Convención vigente para cambios futuros.

## Qué determina el destino

Pregúntate quién usa el material, dónde se ejecuta y si está integrado. Lux abarca el robot físico, sus capacidades, su personalidad y el trabajo de desarrollo. Un repositorio preserva juntos cambios de protocolo que afectan a ambas placas y al panel. Una instalación recibe solo sus componentes.

| Si el contenido… | Destino | Razón |
| --- | --- | --- |
| Coordina una capacidad de la Pi | `luxos/pi5/modules/<area>/` | La lógica reutilizable pertenece a su proceso Python y su punto de entrada es `pi5/main.py`. |
| Se ejecuta en el microcontrolador del robot | `luxos/pico/` | El manifiesto de firmware se puede cotejar con la flash. Ningún cargador de PC ni lector Linux pertenece aquí. |
| Necesita Astro, Node, React o TypeScript | `luxos/web/` | Tiene compilación, dependencias y unidad propias aunque comparta la Pi. |
| Instala, actualiza o configura un destino | `deploy/{pi5,pico,web}/` | Clasifica por lo que instala. Un servicio se define una vez. |
| Ayuda al operador bajo demanda | `tools/` | Una utilidad de escritorio no forma parte del arranque del robot. |
| Es un plano, esquema, modelo o ficha técnica redistribuible | `hardware/` | El archivo físico se guarda junto a su diseño. La justificación y las medidas comprobadas viven en `docs/hardware/`. |
| Explora una hipótesis fuera del sistema activo | `experiments/<plataforma>/<tema>/` | Un ensayo puede fallar sin cambiar el programa residente. Para electrónica nueva usa `pico-wh/`. |
| Comprueba automáticamente el comportamiento esperado | `tests/<destino>/` | Debe poder repetirse sin disponer del robot salvo pruebas de integración explícitas. |
| Explica un hecho, razón, procedimiento o resultado | `docs/` | El conocimiento se encuentra por tema sin requerir el chat original. |
| Carece de uso actual pero tiene valor histórico propio | `archive/` | Fuera de instalación, imports y guías operativas. Las versiones ordinarias ya las preserva Git. |

Si una función abarca varios destinos, separa sus responsabilidades. Por ejemplo, la Pico calcula las consignas, Python lee el USB y la web dibuja las ruedas. El formato común se explica una vez en `docs/luxos/protocols/`. El código de visión se ejecuta con Python aunque lo lance el panel.

## Memoria por tema

- Estado actual responde «qué vimos, dónde y cuándo». Sustituye la observación antigua y enlaza evidencias. No acumules un diario.
- Pendientes recoge una cuestión abierta y el próximo paso observable. Distingue aplazado, propuesto y aprobado. Al resolver, retira el pendiente y conserva el resultado en su sitio.
- Una decisión estable incluye fecha, estado, contexto, elección, razones y consecuencias. Añade una nueva ficha si cambia el criterio, marca la anterior como sustituida y enlaza ambas.
- Inventario recoge piezas y función. Compras distingue favorito, pedido, envío, recepción y montaje. GPIO describe el cableado aprobado. Una ficha de banco conserva el montaje que realmente se probó.
- Personalidad recoge identidad, criterios y lore aprobado. El texto exacto que recibe el modelo pertenece a las fuentes de LuxOS. La Pi mantiene los recuerdos activos. Los respaldos se rigen por la [política del personaje](../../character/README.md#respaldo-en-el-repositorio-privado).
- Instalación explica cómo reconstruir, qué se respalda, qué comprobar y cómo volver atrás. Si cambian rutas, revisa servicios, rutas relativas del panel, herramientas Windows, empaquetado y documentación en el mismo cambio.

## Escribir para consultas selectivas

Las cinco primeras líneas deben permitir descartar el fichero sin leer el resto. Incluye términos reales de búsqueda. Un ejemplo:

```md
# IMU de chasis · MPU-6500

**Alcance.** Deriva del giroscopio con el chasis parado, I²C1, GP26 y GP27.
**Estado.** Propuesto. Sin medidas en el robot.
```

El cuerpo explica configuración, evidencia fechada y entorno, interpretación, incertidumbre y siguiente paso. Incluye enlaces relativos al código y a la decisión cuando ayuden. Una afirmación tiene un hogar principal. En otros lugares usa un enlace o un resumen breve. Si un documento mezcla temas que rara vez se consultan juntos, sepáralos y deja un índice. No crees carpetas vacías por anticipado.

## Ciclo de un experimento

1. Busca por modelo o alias en [experimentos](../experiments/README.md). Actualiza la ficha existente si repites la misma prueba.
2. Para una prueba nueva añade una fila al índice y una ficha. Distingue alimentación, pines, placa y propietario del puerto. Describe por separado datos medidos, lo observado por el usuario y las hipótesis.
3. Solo el usuario cierra un ensayo interactivo. Registra el cierre, estado restaurado y qué sigue sin verificar. Identifica la placa usada en cada resultado. Para repetirlo en otra placa, valida de nuevo el montaje.
4. Si el resultado llega a LuxOS, incorpora su parte mantenida al destino correspondiente, suma una regresión si procede y enlaza desde la ficha. Retira duplicados de trabajo tras cotejarlos. Una demostración en pantalla acredita el cálculo, no el movimiento físico.
5. Conserva fuera de Git los artefactos generados y los datos privados ajenos al [respaldo autorizado](../../character/README.md#respaldo-en-el-repositorio-privado). Antes de archivar o retirar material único, comprueba su copia y registra por qué se conserva.

## Cierre

Cuando añadas, muevas o retires un documento o recurso, revisa su índice temático y actualiza la entrada de [llms.txt](../../llms.txt). Marca al principio de la ficha su alcance, fecha y vigencia. Mantén en la memoria general los motivos y el enlace operativo para evitar dos recetas divergentes.

Valida [pruebas y documentación](testing.md#comprobación-documental). Comprueba enlaces, cambios en índices, instrucciones de instalación y vigencia de los ejemplos. Sigue el [flujo Git](git-workflow.md). Actualiza `AGENTS.md` solo si cambia una regla transversal o la forma de encontrar un tema.


En los README de componentes aplica también título, alcance y estado. Mantén [el índice de docs](../README.md) por necesidades. Si creas una sección extensa dale su propio índice y ajusta la validación. Evita repetir el catálogo en AGENTS.md.

## Retirar material

Si una ruta pierde su función, quítala de las guías operativas y corrige sus consumidores. Archiva prototipos y material histórico con valor propio. Elimina cachés, compilados regenerables y duplicados ordinarios que Git ya conserva cuando no tengan consumidores. Prepara la recuperación antes de retirar una copia y revisa la rotación del personaje en su guía.
