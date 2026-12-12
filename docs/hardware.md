# Hardware y compras

## Instalado o usado en pruebas

| Pieza | Uso conocido |
| --- | --- |
| Raspberry Pi 5 | Equipo principal, Raspberry Pi OS de 64 bits, cámara CSI, audio USB y servicios de Lux. |
| Raspberry Pi Pico WH (RP2040) | Placa del robot. Ejecuta el firmware de telemetría y control de Lux. Se destina a los motores, los drivers y los sensores ligados al movimiento, como la IMU. |
| Raspberry Pi Pico 2 W (RP2350) | Placa de banco para experimentar con sensores y programas en la mesa mientras la Pico WH mantiene el control y la telemetría de Lux. |
| Tarjeta de sonido USB Unitek, micrófono y altavoces pequeños | Reproducción probada. Entrada USB de Lux usada para conversación. El BlackShark del PC se usa para la herramienta de notas de voz. |
| Cámara CSI | Directo y foto disponibles en el panel. El soporte motorizado es otra tarea. |
| GameSir G7 Pro 8K | Mando que el usuario quiere usar para conducir. La ruta PC → Pi → Pico se propuso y queda por implementar y probar. |
| Kit Freenove y protoboard | Material de aprendizaje. Los montajes, pines y resultados de cada sensor se documentan en el [registro de experimentos](experiments.md). |

## Pedidos y montaje

| Elemento | Estado a 5 de diciembre de 2026 |
| --- | --- |
| Cuatro motores TT con cable y ruedas TT para tracción diferencial | Pedido ElectroHobby declarado hecho. La cantidad corresponde a la combinación de cuatro ruedas elegida. Entrega y medidas físicas por comprobar. |
| Soportes de motor | El usuario sustituyó los soportes de metacrilato por los metálicos antes del pedido. |
| Cable de montaje | Incluido en el repaso del pedido de ElectroHobby. La referencia y el metraje quedan pendientes de cotejar con el pedido. |
| Cytron MDD3A | Dos unidades compradas, una en Neven7 y otra en Opencircuit. El mapa aprobado usa un canal por rueda. Recepción y montaje pendientes de verificar. |
| Tornillería M2.5 | Se valoró un kit fotografiado para montar la Pi y el driver. Comprobar tornillos, separadores y arandelas contra los agujeros de las placas. Compra pendiente de confirmación. |
| Conector USB de bornes o adaptador equivalente | Interés para sustituir los cables pelados de la prueba de 5 V. Modelo y compra pendientes de confirmación. |
| Alimentación de tracción | Se compararon NiMH, un pack de radiocontrol y opciones por tiendas. La conversación consultada no confirma un pedido de batería o portapilas. Pendiente elegir o cotejar y comprobar con los TT recibidos. |

## Chasis de dos pisos

La disposición escogida es de dos niveles ligeros. La primera propuesta de **250 × 160 mm abajo**, **220 × 140 mm arriba** y **50 mm entre pisos** es una referencia de trabajo. Cartón firme sirve para presentar componentes y la lámina de madera fina sigue en consideración.

Antes de cortar, usa las ruedas, soportes y tornillos reales para dibujar la huella y la altura. Reserva acceso a bornes, USB, alimentación y apagado. Coloca el conjunto con la batería en su posición prevista y comprueba despeje de las ruedas, la abertura de la cámara y el espacio para los conectores. La alimentación de motores y la de la Pi se dimensionan para sus cargas reales.

## Mapa de GPIO del chasis RC

Distribución aprobada el 8 de diciembre de 2026 para la Pico WH, con el USB arriba y un MDD3A a cada lado. Los dos bloques de cuatro señales y sus masas quedan enfrentados. Las entradas A y B se indican tal como aparecen en el Cytron. El número de pin físico corresponde al conector de 40 pines de la Pico.

| Rueda | Cytron y canal | Entrada A | Entrada B |
| --- | --- | --- | --- |
| Delantera izquierda | Izquierdo · M1 | GP10 (pin 14) | GP11 (pin 15) |
| Trasera izquierda | Izquierdo · M2 | GP12 (pin 16) | GP13 (pin 17) |
| Delantera derecha | Derecho · M1 | GP21 (pin 27) | GP20 (pin 26) |
| Trasera derecha | Derecho · M2 | GP19 (pin 25) | GP18 (pin 24) |

| Conexión | Señal en la Pico | Pin físico |
| --- | --- | --- |
| GND de control del Cytron izquierdo | GND | 18 |
| GND de control del Cytron derecho | GND | 23 |
| IMU · SDA | GP26 (I²C1 SDA) | 31 |
| IMU · SCL | GP27 (I²C1 SCL) | 32 |
| IMU · GND | GND | 28 |
| IMU · alimentación | 3V3 OUT | 36 |

El mapa está aprobado para el cableado. La prueba física de cada salida y el sentido de cada rueda se comprobarán con los drivers y motores montados.
