# Pedidos y montaje

**Alcance.** Criterios para elegir componentes de Lux, proveedores, pedidos y montaje.
**Estado.** Entregas y uso según el usuario a 16 de diciembre de 2026.

## Criterios de selección

**Error de asesoramiento documentado el 14 de diciembre de 2026.** El asistente propuso motores TT por coste y sencillez. Después limitó las búsquedas a ese formato como si lo hubiera exigido el usuario. Eso dejó fuera otras soluciones y confundió el presupuesto del primer montaje con la calidad que se busca a largo plazo para [Lux](../project/vision.md).

**Decisión del usuario.** Seguir con los TT actuales hasta conseguir que la plataforma se mueva. Las [alternativas con encoder](motor-options.md) sirven para conocer prestaciones y costes futuros. Otras prioridades, como una impresora 3D, pueden adelantarse a esa inversión. El modelo y el calendario siguen abiertos.

Para cualquier componente, desde sensores hasta motores o alimentación, aplicar estos criterios.

1. Distinguir entre resolver una necesidad actual, explorar una mejora futura y conocer cuánto cuesta alcanzar cierto nivel de calidad. Si faltan datos que cambien la selección, preguntar qué etapa se está valorando, qué prestaciones importan o cuánto se quiere gastar. Evitar deducirlo de compras anteriores.
2. Partir de la función que debe cumplir la pieza. Diferenciar requisitos del usuario, límites físicos y preferencias sugeridas por el asistente. Si otro formato encaja mejor, explicar qué permite mejorar, qué se conserva y qué habría que sustituir.
3. Comparar la calidad con datos relevantes para el uso previsto. Señalar qué acredita la ficha, qué se ha probado y qué sigue sin conocerse. Incluir en el coste los accesorios y cambios necesarios. Mantener separadas las referencias de futuro y las compras previstas.

## Pedidos y montaje

| Elemento | Último estado comunicado hasta el 16 de diciembre de 2026 |
| --- | --- |
| Cuatro motores TT con cable y ruedas TT | ElectroHobby. Los cuatro montados y usados en las [primeras maniobras en suelo](drivetrain.md#registro). Holgura del eje y deslizamiento ocasional de goma sobre llanta observados por el usuario. |
| Soportes de motor | Metálicos compactos de ElectroHobby recibidos. Difícil trasladar las roscas a la madera. El 12 de diciembre el usuario confirmó la compra de soportes tras elegir las escuadras en L de Funduino (referencia consultada F23108183). Recepción y ajuste pendientes. |
| TT Yahboom con encoder | Comprados en Amazon.de. [Referencia compartida en Amazon.es](https://www.amazon.es/gp/product/B0HCT76NGX). Enviados desde China por YunExpress según el usuario. El vendedor comunicó envío por canal libre de impuestos. Entrega estimada el 4 de enero de 2027, pendiente de recepción, comprobación y montaje. |
| Otros TT de Funduino | Se valoraron el metálico 1:90 sin cables y el de 6 V con encoder Hall y cable. Sin compra comunicada. |
| Cable de montaje | Incluido en el repaso del pedido de ElectroHobby. La referencia y el metraje quedan pendientes de cotejar con el pedido. |
| Cytron MDD3A | Unidad de Neven7 recibida y usada con dos TT por canal. Opencircuit comunicó que preveía despachar la segunda el 16 de diciembre. Recepción pendiente. El [mapa de dos drivers](gpio.md) reserva un canal por rueda. |
| Tornillería M2.5 | Se valoró un kit fotografiado para montar la Pi y el driver. Comprobar tornillos, separadores y arandelas contra los agujeros de las placas. Compra pendiente de confirmación. |
| Conector USB de bornes o adaptador equivalente | Interés para sustituir los cables pelados de la prueba de 5 V. Modelo y compra pendientes de confirmación. |
| Alimentación de tracción | KAVAN RX NiMH AA de 4,8 V y 2000 mAh recibida y utilizada en suelo. Cargador recibido. La [ficha de la versión plana](https://kavanrc.com/en/item/kavan-nimh-aa-2000mah-4-8v-rx-150963) indica 6 A de descarga máxima. Queda cotejar variante exacta y medir tensión bajo carga. |


Para búsquedas y recomendaciones de compra usar exclusivamente Amazon España salvo excepción explícita para ese pedido. Las compras previas en ElectroHobby, Neven7 y Opencircuit no crean excepciones generales. Valorar el total con portes, plazos y posibilidad de reutilizar material. Distinguir favorito, pedido, enviado, entregado, montado y probado.
