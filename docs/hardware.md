# Hardware y compras

## Instalado o usado en pruebas

| Pieza | Uso conocido |
| --- | --- |
| Raspberry Pi 5 | Equipo principal, Raspberry Pi OS de 64 bits, cámara CSI, audio USB y servicios de Lux. |
| Raspberry Pi Pico WH | Placa original identificada por el usuario como W con pines presoldados. GP14 es entrada del botón activo a masa y GP15 controla el LED verde con resistencia de 220 Ω. La Pico 2 W presoldada fue una opción contemplada. |
| Tarjeta de sonido USB Unitek, micrófono y altavoces pequeños | Reproducción probada. Entrada USB de Lux usada para conversación. El BlackShark del PC se usa para la herramienta de notas de voz. |
| Cámara CSI | Directo y foto disponibles en el panel. El soporte motorizado es otra tarea. |
| GameSir G7 Pro 8K | Mando que el usuario quiere usar para conducir. La ruta PC → Pi → Pico se propuso y queda por implementar y probar. |
| Kit Freenove y protoboard | Material de aprendizaje. Se probó LED en GP16, ultrasónico con Echo GP16 y Trig GP18, y DHT11 con datos en GP16. Se retiraron el ultrasónico y el LCD de ese montaje. El servo de plástico se apartó tras las dificultades de recorrido. |

## Pedidos y montaje

| Elemento | Estado a 5 de diciembre de 2026 |
| --- | --- |
| Cuatro motores TT con cable y ruedas TT para tracción diferencial | Pedido ElectroHobby declarado hecho. La cantidad corresponde a la combinación de cuatro ruedas elegida. Entrega y medidas físicas por comprobar. |
| Soportes de motor | El usuario sustituyó los soportes de metacrilato por los metálicos antes del pedido. |
| Cable de montaje | Incluido en el repaso del pedido de ElectroHobby. La referencia y el metraje quedan pendientes de cotejar con el pedido. |
| Cytron MDD3A | Comprado en Neven7 por alrededor de 20 €, con recogida MRW. Envío y recepción pendientes de confirmación. Un canal para cada pareja lateral es el diseño previsto. |
| Tornillería M2.5 | Se valoró un kit fotografiado para montar la Pi y el driver. Comprobar tornillos, separadores y arandelas contra los agujeros de las placas. Compra pendiente de confirmación. |
| Conector USB de bornes o adaptador equivalente | Interés para sustituir los cables pelados de la prueba de 5 V. Modelo y compra pendientes de confirmación. |
| Alimentación de tracción | Se compararon NiMH, un pack de radiocontrol y opciones por tiendas. La conversación consultada no confirma un pedido de batería o portapilas. Pendiente elegir o cotejar y comprobar con los TT recibidos. |

## Chasis de dos pisos

La disposición escogida es de dos niveles ligeros. La primera propuesta de **250 × 160 mm abajo**, **220 × 140 mm arriba** y **50 mm entre pisos** es una referencia de trabajo. Cartón firme sirve para presentar componentes y la lámina de madera fina sigue en consideración.

Antes de cortar, usa las ruedas, soportes y tornillos reales para dibujar la huella y la altura. Reserva acceso a bornes, USB, alimentación y apagado. Coloca el conjunto con la batería en su posición prevista y comprueba despeje de las ruedas, la abertura de la cámara y el espacio para los conectores. La alimentación de motores y la de la Pi se dimensionan para sus cargas reales. El plan de tracción y el tipo de cableado se documentarán al probarlos con el driver y los motores que lleguen.

## Aprendizajes de banco

- El divisor de Eco usó dos resistencias de **10 kΩ**. El ultrasónico reaccionó a la mano, con lecturas dispersas frente a paredes oblicuas o distantes. Quedó como prueba de aprendizaje.
- El LCD1602 I²C de la prueba se detectaba en `0x27`. Con VBUS se vieron bloques y se midieron unos **4,8 V** en las líneas I²C. Se dejó apartado a la espera de una forma de adaptar niveles entre ese módulo y la Pico.
- El servo se alimentó con 5 V del hub USB y masa común con la Pico. Una sesión de calibración acabó sin recorrido útil acordado. Para el soporte pan/tilt se consideraron SG92R y una montura de dos ejes.
