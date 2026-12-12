# Lux · Cuatro opciones de tracción

**Alcance.** Referencia histórica de Lux.
**Estado.** Archivado. Las rutas y órdenes originales pueden haber caducado.

Precios con IVA consultados el 4 de diciembre de 2026. Las cuatro opciones reutilizan la Raspberry Pi 5 y la Pico. La batería y la tornillería adicional se presupuestan aparte.

| Opción | Montaje | Piezas antes de portes | Portes |
| --- | --- | ---: | --- |
| Baron 4WD | Chasis de aluminio con cuatro ruedas motrices | 85,25 € · 92,30 € con el adaptador de la Pico | Opencircuit desde 12,50 € |
| Black Gladiator | Chasis de aluminio con dos orugas | 50,75 € | Opencircuit desde 12,50 € |
| Mecanum | Cuatro ruedas omnidireccionales sobre cartón | 74,00 € con Maker Drive | Opencircuit desde 12,50 € |
| Ruedas normales | Cuatro ruedas TT sobre cartón | 27,72 € | ElectroHobby y Opencircuit |

## 1. Baron 4WD · El pack más completo

| Cantidad | Pieza | Precio unitario | Subtotal |
| ---: | --- | ---: | ---: |
| 1 | DFRobot Baron 4WD ROB0025. Chasis de aluminio, cuatro motores, cuatro ruedas y dos encoders. [Opencircuit](https://opencircuit.es/producto/baron-4wd-mobile-robot-platform-arduino) | 72,25 € | 72,25 € |
| 1 | Cytron MDD3A. Driver de dos canales con entradas compatibles con la Pico. [Opencircuit](https://opencircuit.es/producto/3amp-4v-16v-dc-motor-driver-2-channels) | 13,00 € | 13,00 € |
| 1 opcional | Kitronik Pin Breakout. Para atornillar la Pico al chasis si hace falta un soporte. [Opencircuit](https://opencircuit.es/producto/kitronik-pin-breakout-raspberry-pi-pico) | 7,05 € | 7,05 € |

El chasis montado mide unos 23 × 18,5 cm por fuera. Los dos motores izquierdos van en paralelo a un canal del Cytron y los dos derechos al otro. [Ficha del Baron](https://wiki.dfrobot.com/rob0025/)

## 2. Black Gladiator · Orugas

| Cantidad | Pieza | Precio unitario | Subtotal |
| ---: | --- | ---: | ---: |
| 1 | DFRobot Black Gladiator ROB0153. Chasis de aluminio, dos motores y dos orugas. [Opencircuit](https://opencircuit.es/producto/black-gladiator-tracked-robot-chassis) | 37,75 € | 37,75 € |
| 1 | Cytron MDD3A. Un canal para cada motor. [Opencircuit](https://opencircuit.es/producto/3amp-4v-16v-dc-motor-driver-2-channels) | 13,00 € | 13,00 € |

El conjunto mide 19,3 × 16,3 × 6 cm. La placa central ronda los 14 × 8 cm. Sirve de punto de partida para presentar la Pi 5, la Pico y el driver con los cables puestos. Los motores admiten 6–12 V. [Ficha del chasis](https://www.dfrobot.com/product-1860.html) · [Medida de la placa central](https://botland.com.pl/podwozia-robotow/15103-black-gladiator-gasienicowe-podwozie-robota-z-napedem-dfrobot-rob0153-6959420915026.html)

## 3. Mecanum · Movimiento lateral

| Cantidad | Pieza | Precio unitario | Subtotal |
| ---: | --- | ---: | ---: |
| 2 pares | Adafruit 4990 de 48 mm. Cada par trae una rueda izquierda y una derecha. [Opencircuit](https://opencircuit.es/producto/left-en-right-mecanum-wheel-pair-48mm-diameter) | 15,50 € | 31,00 € |
| 4 | Motores Adafruit TT 3777, de 3–6 V, con cables. Las ruedas encajan directamente en el eje. [Opencircuit](https://opencircuit.es/producto/dc-gearbox-motor-inch-tt-motor-inch-200rpm-3) | 7,25 € | 29,00 € |
| 2 | Cytron Maker Drive. Cada placa da dos canales independientes. [Opencircuit](https://opencircuit.es/producto/maker-drive-simplifying-h-bridge-motor-driver) | 7,00 € | 14,00 € |

Cada uno de los cuatro motores tiene su propio canal. Las ruedas iguales se montan en diagonales opuestas sobre una base de cartón firme. Así Lux puede avanzar, girar y desplazarse de lado. [Ficha de las ruedas](https://www.adafruit.com/product/4990)

La combinación con Maker Drive está pensada para las primeras pruebas a 4,5 V. Adafruit midió 1,2 A por motor bloqueado a ese voltaje y Cytron especifica 1,5 A de pico por canal. Con **dos MDD3A** en lugar de los Maker Drive, el total sube a **86,00 €** antes de portes y hay más margen de corriente. [Datos del motor](https://www.adafruit.com/product/3777) · [Ficha del Maker Drive](https://www.cytron.io/kit-by-cytron/p-maker-drive-simplifying-h-bridge-motor-driver-for-beginner)

## 4. Ruedas normales · Base de cartón

| Cantidad | Pieza | Precio unitario | Subtotal |
| ---: | --- | ---: | ---: |
| 4 | Motores TT de 3–6 V con los cables soldados. [ElectroHobby](https://www.electrohobby.es/motor-dc/265-motor-tt-con-cables.html) | 2,39 € | 9,56 € |
| 4 | Ruedas TT de 66 mm para esos motores. [ElectroHobby](https://www.electrohobby.es/motor-dc/264-rueda-tt.html) | 1,29 € | 5,16 € |
| 1 | Cytron MDD3A. Un canal para los dos motores izquierdos y otro para los dos derechos. [Opencircuit](https://opencircuit.es/producto/3amp-4v-16v-dc-motor-driver-2-channels) | 13,00 € | 13,00 € |

Los cuatro motores van anclados al cartón. Los dos de cada lado se conectan en paralelo a su canal. Lux puede avanzar, retroceder y girar sobre sí mismo.

## Control con el GameSir

El planteamiento para la primera prueba es conectar el receptor del GameSir G7 Pro 8K al PC. El PC envía las órdenes por Wi-Fi a la Pi 5 y esta se las pasa por USB a la Pico. La Pico controla los motores y los para si deja de recibir órdenes. [Manual del GameSir](https://gamesir.com/support/manuals/gamesir-g7-pro-aimlabs-edition)
