# Tracción futura de Lux · Pololu 25D y 37D con encoder

**Alcance.** Alternativas a los TT para cuatro ruedas, dos Cytron MDD3A y Pico 2 W. Pololu 4865 y 4692, mecánica, alimentación a 12 V y presupuesto de Opencircuit.
**Estado.** 14 de diciembre de 2026 · referencia para una posible V2, V3 o V4 de Lux, sin versión asignada. Ambas opciones quedan fuera del presupuesto a corto plazo. Sin compra prevista ni pruebas físicas.

> **Cambio del 19/12/2026.** Plataforma Pico 2 W (RP2350), banco Pico WH (RP2040). Las pruebas anteriores conservan la placa original. Verificar identidad y puerto antes de repetirlas.

## Qué aporta esta comparación

Lux es un [proyecto personal de robótica autónoma a largo plazo](../project/vision.md). La conducción con mando es la primera etapa del desarrollo físico. Esta comparación documental sirve para estimar cuánto costarían los motores, las fijaciones y las ruedas de una futura revisión y distinguir qué aspectos de la calidad mecánica se pueden evaluar antes de comprar.

La holgura observada está en los ejes de los TT recibidos. También costó trasladar los agujeros de sus soportes a la madera. El formato TT fue una recomendación inicial por coste y sencillez. Lux puede usar otros formatos. El objetivo es poder fijar y alinear bien los motores, sostener las ruedas y regular su velocidad individualmente.

La [guía de tracción](drivetrain.md) sigue describiendo el montaje inicial con TT. Los dos diseños de esta ficha conservan los **dos Cytron, un canal por rueda, y la controladora de la plataforma, hoy Pico 2 W (RP2350)**. Los presupuestos incluyen ruedas y soportes nuevos. No se presupone que encajen los de los TT.

**Diferencias para una futura revisión.** El conjunto 25D cuesta 56,90 € menos y sus cuatro motores pesan 396 g menos. El 37D ofrece un eje más grueso y mayor par de bloqueo estimado a igual velocidad en vacío. La elección depende de la masa final, del espacio y del esfuerzo al girar sobre el suelo real. Ninguna ficha consultada cuantifica el juego lateral del eje ni permite prometer que desaparezca.

## Comparación en el mismo punto de alimentación

| Dato de fabricante salvo donde se indica | [25D MP 47:1 · 4865](https://www.pololu.com/product/4865/specs) | [37D 30:1 · 4692](https://www.pololu.com/product/4692/specs) |
| --- | ---: | ---: |
| Tensión nominal del motor | 12 V | 24 V |
| Tensión usada en esta comparación | **12 V** | **12 V** |
| Velocidad en vacío | 170 rpm | 170 rpm |
| Corriente en vacío por motor | 100 mA | 80 mA |
| Corriente de bloqueo estimada por motor | 1,8 A | 1,7 A |
| Par de bloqueo estimado por motor | 6,4 kgf·cm | 8,1 kgf·cm |
| Suma teórica de cuatro bloqueos, calculada | 7,2 A | 6,8 A |
| Diámetro × longitud del cuerpo, sin eje | 25 × 67 mm | 37 × 68 mm |
| Eje en D, diámetro × saliente | 4 × 12,5 mm | 6 × 16 mm |
| Peso por unidad / cuatro motores | 101 g / 404 g | 200 g / 800 g |
| Encoder Hall A/B, cuentas por vuelta del motor en ×4 | 48 | 64 |
| Cuentas por vuelta de salida en ×4 | ≈ 2.249 | 1.920 |

El **4692 es la versión nominal de 24 V utilizada a 12 V**. Pololu publica ese punto de trabajo por separado. Los MDD3A admiten de 4 a 16 V. **Nunca aplicar 24 V a estos drivers.** El [4752 de 12 V](https://www.pololu.com/product/4752/specs) tiene el mismo formato y relación, pero su bloqueo estimado a 12 V es de 5,5 A. Supera los 5 A de pico por canal. No es intercambiable en este diseño.

El bloqueo es una extrapolación extrema. Mantener el eje bloqueado puede dañar el motor. Para comparar funcionamiento sostenido, el 4865 tiene un punto de máxima eficiencia publicado a 12 V de 140 rpm, 0,86 kgf·cm y 0,28 A. El dato de máxima eficiencia del 4692 corresponde a 24 V y queda fuera de esta comparación. Con ruedas de 80 mm, 170 rpm equivalen a unos 2,56 km/h en vacío. La velocidad y el par disponibles en marcha quedan por medir.

## Presupuestos para cuatro ruedas

Precios con IVA para España observados en Opencircuit el 14 de diciembre de 2026. La tienda mostraba existencias en almacén externo para ambos conjuntos y [envío gratuito a España desde 150 €](https://opencircuit.es/informaci%C3%B3n-sobre-pedidos). Revalidar referencias, cantidades, precios y plazo antes de pedir.

### A · Pololu 25D MP

| Pieza y referencia | Unidades de venta | Precio por unidad de venta | Importe |
| --- | ---: | ---: | ---: |
| [Motor 4865 con encoder y cable](https://opencircuit.es/producto/471-metal-gearmotor-25dx67l-mm-mp-12v-48-cpr) | 4 | 50,00 € | 200,00 € |
| [Soportes 2676, pareja](https://opencircuit.es/producto/pololu-25d-mm-metal-gearmotor-bracket-pair) | 2 | 16,45 € | 32,90 € |
| [Ruedas 3690 Multi-Hub 80 × 10 mm, pareja](https://opencircuit.es/producto/pololu-multi-hub-wheel-w-inserts-3mm-4mm) | 2 | 17,60 € | 35,20 € |
| [Adaptador lógico 74LVC245, Adafruit 735](https://opencircuit.es/producto/74lvc245-breadboard-friendly-8-bit-logic-level) | 1 | 5,25 € | 5,25 € |
| **Subtotal A** | | | **273,35 €** |

El [4865](https://www.pololu.com/product/4865) lleva reductora metálica de engranajes rectos. Cada soporte incluye dos tornillos M3 para fijar el motor y ofrece siete agujeros y doce ranuras para ajustar su posición sobre la base. Las [ruedas 3690](https://www.pololu.com/product/3690) incluyen la pinza para el eje en D de 4 mm, la placa roscada y tres tornillos de apriete por rueda.

### B · Pololu 37D con primera etapa helicoidal

| Pieza y referencia | Unidades de venta | Precio por unidad de venta | Importe |
| --- | ---: | ---: | ---: |
| [Motor 4692 con encoder y cable](https://opencircuit.es/producto/301-metal-gearmotor-37dx68l-mm-24v-64-cpr) | 4 | 56,50 € | 226,00 € |
| [Soportes en L 1084, pareja](https://opencircuit.es/producto/l-bracket-37d-metalen-gearmotors-2-pack) | 2 | 17,75 € | 35,50 € |
| [Bujes 1999 de 6 mm con roscas M3, pareja](https://opencircuit.es/producto/universal-aluminum-mounting-hub-6mm-shaft-m3) | 2 | 18,20 € | 36,40 € |
| [Ruedas 1430 de 80 × 10 mm, pareja](https://opencircuit.es/producto/pololu-wheel-80-10mm-pair-black) | 2 | 13,55 € | 27,10 € |
| [Adaptador lógico 74LVC245, Adafruit 735](https://opencircuit.es/producto/74lvc245-breadboard-friendly-8-bit-logic-level) | 1 | 5,25 € | 5,25 € |
| **Subtotal B** | | | **330,25 €** |

El [4692](https://www.pololu.com/product/4692) usa engranajes helicoidales en la primera etapa para reducir ruido y mejorar la eficiencia. Cada [soporte 1084](https://www.pololu.com/product/1084) incluye seis M3 para el motor. La [rueda 1430](https://www.pololu.com/product/1430) necesita el [buje 1999](https://www.pololu.com/product/1999) para el eje de 6 mm. El buje incluye los prisioneros del eje. Los tornillos M3 que unen rueda y buje se compran aparte.

**Fuera de ambos subtotales** quedan la fuente de tracción, el cargador que corresponda, la distribución eléctrica, las fijaciones a la madera y los consumibles de montaje. En B también falta la tornillería rueda-buje. El precio final de la conversión sigue abierto.

## Alimentación, encoder y software

- **Tracción.** Cada [Cytron MDD3A](https://www.cytron.io/c-stepper-driver/p-3amp-4v-16v-dc-motor-driver-2-channels) admite 3 A continuos y 5 A de pico por canal. A 12 V las dos opciones encajan con un motor por canal. La [batería pedida](purchases.md) es de 4,8 V nominales. Estos cálculos suponen otra alimentación. Quedan por decidir batería, tensión a plena carga, descarga admisible, conectores y protección. La suma de bloqueos de la tabla no representa el consumo habitual.
- **Cableado.** Los dos motores traen seis conductores de unos 20 cm en conector hembra 1×6 de paso 2,54 mm. Se pueden separar los dos conductores de potencia para las bornas sin soldar al motor. Comprobar la longitud hasta cada driver con el chasis presentado.
- **Lectura.** Los encoders admiten 3,5–20 V y su nivel alto sigue la alimentación. La propuesta usa 5 V para los encoders y un [74LVC245](https://www.adafruit.com/product/735) alimentado a 3,3 V para las ocho señales A/B hacia la Pico 2 W. El chip cabe en protoboard. Verificar los niveles y el consumo de la fuente de 5 V. Queda pendiente asignar las entradas en el [mapa GPIO](gpio.md).
- **Control.** Conservar la parada, el rearme en neutro y la protección de inversión. El [apartado de encoders](four-channel-drive.md#qué-sensores-permitirían-mejorar-después) explica cómo pasar de cuentas a rpm y distinguir la consigna del giro medido. Las cifras de la tabla suponen los cuatro flancos por ciclo. Confirmar signo y cuentas por vuelta en cada rueda antes de ajustar el regulador.

## Si se reconsidera la tracción en una futura versión

1. Estimar la masa del robot completo y presentar dos motores enfrentados sobre el [chasis](chassis.md), incluidos los soportes, la salida de los cables y el espacio de giro de las ruedas.
2. Separar el juego axial del eje, el movimiento lateral bajo carga, la holgura al invertir el giro y el ajuste rueda-eje. El encoder mide el giro del motor y no detecta por sí solo todos esos efectos.
3. Si se prueba una opción, registrar la tensión bajo carga, la corriente de arranque y giro sobre el suelo, las rpm, la desviación en recta y la temperatura. Distinguir resultados de banco de estimaciones. Anotar la elección o el pedido solo cuando se confirme.
