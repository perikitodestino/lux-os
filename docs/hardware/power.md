# Alimentación y autonomía

**Alcance.** Tracción, Pi 5, autonomía, recarga manual y automática, estación de carga e integración con LuxOS.
**Estado.** 16 de diciembre de 2026. Tracción probada en suelo. Alimentación móvil de la Pi en estudio. Sin selección de batería para la Pi, compra prevista, implementación ni ensayos de autonomía. Revisar desde cero cuando se plantee incorporar la Pi al chasis.

> **Cambio del 19/12/2026.** Plataforma Pico 2 W (RP2350), banco Pico WH (RP2040). Las pruebas anteriores conservan la placa original. Verificar identidad y puerto antes de repetirlas.

## Objetivos y prioridades del usuario

Lux debe poder volver a una base y recargarse por sí mismo en el futuro. Una hora de funcionamiento del robot entre cargas sería razonable. Al principio se enchufará a mano. Se busca un presupuesto intermedio para el conjunto, incluidos alimentación, cargador, conexiones y montaje. No hay un importe cerrado. Interesa conocer la carga desde LuxOS, mostrarla en el panel y gestionar el apagado.

En las [primeras maniobras](drivetrain.md#registro) la KAVAN alimentó la tracción y el PC alimentó la Pico WH por USB. El usuario percibió pérdida de fuerza. No se midió la tensión bajo carga ni se determinó el estado de carga a partir del LED del cargador.

El 17 de diciembre el usuario consiguió alimentar la WH desde el POCO F7 mediante un adaptador OTG USB-C a USB-A hembra y el cable micro-USB. El ajuste del móvil seguía deshabilitado. La placa respondió al ping y se cotejó la MAC con la WH por USB. Queda medir la duración. La prueba OTG corresponde a la WH. Falta confirmarla con la Pico 2 W de la plataforma. La KAVAN compartida con una rama regulada a VSYS queda como alternativa por estudiar.

El usuario no tiene reguladores de alimentación. Para esta compra busca en Amazon España un módulo completamente montado, con cables de fábrica o bornes de entrada y salida ya instalados. Un regulador DC-DC alimenta la placa. Un conversor de nivel lógico adapta señales, como SDA y SCL entre 3,3 V y 5 V, y se elige aparte. No hay un modelo de compra confirmado.

La plataforma inferior ya se movió sin depender de la Pi 5. Retomar este estudio cuando esa plataforma funcione y se conozcan mejor el peso y el espacio disponible. Los TT con encoder están [pedidos](purchases.md). Sigue abierta la fabricación de los pisos por corte láser o fresado. Antes de filtrar productos, confirmar presupuesto y prioridades de esa etapa.

## Evolución propuesta, sin versiones asignadas

| Etapa | Alimentación | Recarga |
| --- | --- | --- |
| Prototipo de madera | Kavan para tracción, Pico 2 W para control. Concretar cómo se alimentará la Pico en movimiento | Manual |
| Incorporación de la Pi 5 | Batería independiente gestionada para la Pi y sus periféricos | Cable manual |
| Integración energética | Monitorización de ambas baterías si se mantienen separadas | Conector exterior accesible |
| Autonomía | Gestión energética desde LuxOS | Estación automática |

El boceto local `prototipo.png` (Base · concepto 02, 280 × 200 mm) sitúa la Pi delante, entre los motores, y la Kavan detrás. Una variante subiría la Pi, refrigeración, cámara, audio, micrófono y futuro HAT de IA al segundo piso. Abajo quedarían los cuatro TT, los dos Cytron, la controladora de tracción (Pico 2 W desde el 19/12) y ambas baterías para mantener bajo el centro de gravedad. La huella liberada de 85 × 56 mm es orientativa. Faltan altura, fijaciones, conectores, radios de cable y reparto de masas.

## Alimentación de la Pi 5

Comparar un UPS para Pi 5 con celdas reemplazables, una batería con convertidor DC-DC y una batería externa USB-C PD. Para alimentar por USB-C interesa que la fuente y el cable permitan negociar **5 V y 5 A sostenidos**. Según la [guía de Raspberry Pi](https://pip-assets.raspberrypi.com/categories/685-app-notes-guides-whitepapers/documents/RP-009856-WP-1-USB%20Power%20delivery%20on%20Raspberry%20Pi%205.pdf), con 5 V y 3 A el límite USB predeterminado es 600 mA en total, con 5 V y 5 A detectados sube a 1,6 A. Una potencia anunciada a tensiones superiores no acredita ese perfil. Con un UPS o convertidor comprobar también cómo reconoce la Pi la alimentación disponible.

La opción de interés para estudiar es una batería de litio reemplazable con UPS. Verificar por modelo si admite carga mientras alimenta la Pi, lectura de tensión, corriente y porcentaje por I²C, apagado ordenado y recuperación automática al volver la alimentación. Si la Pi está apagada, el rearranque depende del hardware de alimentación.

```text
Cable manual o contactos de la estación
                 │
        Gestión de carga / UPS ─── Batería de la Pi
                 ├── Alimentación 5 V / 5 A ── Pi 5
                 └── Monitorización I²C ────── LuxOS
```

Esquema funcional. La tracción queda separada inicialmente. En una revisión futura comparar una fuente común con dos baterías que compartan estación y dispongan de circuitos de carga adecuados a cada química. El regreso autónomo requiere energía disponible tanto para los motores como para la electrónica.

## Autonomía estimada de la electrónica

Horas estimadas = capacidad nominal en Wh × 0,85 / potencia media en W. El 85 % de rendimiento y las tres cargas son hipótesis. Cifras redondeadas al minuto, sin motores ni reserva de regreso.

| Energía nominal | 10 W | 15 W | 20 W |
| --- | --- | --- | --- |
| 15 Wh | 1 h 17 min | 51 min | 38 min |
| 25 Wh | 2 h 8 min | 1 h 25 min | 1 h 4 min |
| 35 Wh | 2 h 59 min | 1 h 59 min | 1 h 29 min |

Explorar inicialmente 25–35 Wh. Recalcular con medidas reales de cámara, procesamiento de IA, audio, refrigeración y demás periféricos. Estimar por separado cuánto dura la tracción. Con dos baterías, la que antes llegue a su reserva limita el tiempo útil del robot.

## Baterías y UPS explorados a largo plazo

Las referencias ilustran distintas maneras de distribuir el peso, alimentar la Pi y gestionar la carga. No hay modelo preferido por el usuario ni compromiso de conservar estos diseños. El prototipo inicial con la Pico y los TT sigue su curso. Precios, disponibilidad y coste total sin confirmar.

| Referencia del fabricante | Qué interesa para Lux | Qué habría que comprobar |
| --- | --- | --- |
| [Geekworm X1209](https://wiki.geekworm.com/X1209/en) con portabaterías X12-A1 | Cuatro 18650 separadas de la placa. Permitiría estudiar baterías abajo y Pi arriba. Salida máxima de 5,1 V y 6 A, tensión y porcentaje por I²C, autoarranque. Entrada USB-C de 5 V y 5 A o DC de 6–18 V | Longitud y sección de los cables entre pisos, espacio para el HAT de IA y posibilidad de usar la entrada DC con una base de 12 V. El fabricante recomienda fuente de 12 V y al menos 3 A para esa entrada |
| [Waveshare UPS Module 3S](https://www.waveshare.com/wiki/UPS_Module_3S) | Tres 18650 en serie, placa independiente de 93 × 60 mm, salida continua de 5 V y 5 A, I²C y carga simultánea con cargador de 12,6 V y 2 A | Ocupa 8 × 4 mm adicionales respecto a la huella de la Pi, antes de conectores. Comprobar reconocimiento de la alimentación por la Pi y caída de tensión |
| [Geekworm X1202](https://wiki.geekworm.com/X1202/en) | Cuatro 18650 debajo de la Pi mediante contactos de muelle. Hasta 5,1 V y 5 A, I²C, entrada USB-C de 5 V y 5 A o DC de 6–18 V. Deja libre la cabecera de 40 pines | Masa en el piso superior, altura, acceso y condiciones de instalación y carga sobre un chasis de madera |
| [Waveshare UPS HAT (E)](https://docs.waveshare.com/UPS-HAT-E) | Cuatro 21700, placa de 88 × 56 mm, salida especificada de 5 V y 6 A, I²C, autoarranque y USB-C bidireccional de hasta 40 W | Peso del conjunto, espacio vertical y utilidad real de tanta capacidad |

Con el mismo rendimiento hipotético del 85 %, celdas de 3,7 V nominales y cargas constantes, estos ejemplos permiten comparar tamaños. Los valores máximos de salida de las placas no acreditan potencia continua dentro del chasis.

| Ejemplo de celdas | Energía nominal | A 15 W | A 20 W |
| --- | ---: | ---: | ---: |
| 3 × 18650 de 3500 mAh | 38,85 Wh | 2 h 12 min | 1 h 39 min |
| 4 × 18650 de 3500 mAh | 51,8 Wh | 2 h 56 min | 2 h 12 min |
| 4 × 21700 de 5000 mAh | 74 Wh | 4 h 12 min | 3 h 9 min |

También se plantearon packs comerciales cerrados con protección y conectores de fábrica, y estudiar LiFePO₄ con su propia electrónica compatible. No se presupone que estas placas admitan otra química. Para una futura carga autónoma, revisar las instrucciones de seguridad de cada revisión, materiales de montaje, protecciones y [supervisión térmica](thermal-monitoring.md). La posibilidad de cargar y alimentar a la vez no demuestra aptitud para carga desatendida.

Al retomar, volver a comparar el mercado según consumo medido, masa, presupuesto y mecánica reales. Verificar el funcionamiento en batería, enchufado, al acoplarse, al perder alimentación y al recuperarla. La lista queda abierta a otras arquitecturas.

## Estación de carga automática

1. Localizar un AprilTag en la estación con la cámara y estimar orientación y distancia.
2. Aproximarse con correcciones de movimiento apoyadas en encoders si se incorporan. Evaluar sensores ToF para el tramo final.
3. Usar guías convergentes para corregir pequeños errores laterales. Una futura impresora 3D permitiría iterar la geometría y los soportes.
4. Comparar contactos de muelle (*pogo pins*) y conector magnético. Confirmar eléctricamente que ha empezado la carga antes de dar el acoplamiento por completado.

```text
      ESTACIÓN DE CARGA
     ┌─────────────────┐
     │    AprilTag     │
     │      ●   ●      │
     └──╲           ╱──┘
         ╲         ╱
          ┌───────┐
          │  LUX  │
          └───────┘
              ↑
```

## Integración propuesta en LuxOS

Posible distribución dentro del software de la Pi, pendiente de diseño e implementación.

| Archivo propuesto en `modules/power/` | Responsabilidad |
| --- | --- |
| `battery.py` | Acceso a cada batería y a su estado de carga |
| `monitoring.py` | Medidas, validez de los datos y publicación en el panel |
| `charging.py` | Detección de alimentación externa y confirmación de carga |
| `docking.py` | Coordinación con navegación para regresar y acoplarse |
| `power_manager.py` | Reservas, prioridades, apagado y recuperación |

Ejemplo de umbrales configurables, pendientes de medir consumo de regreso y precisión de los indicadores. Si hay dos baterías, evaluar el riesgo de cada una por separado.

| Carga disponible | Comportamiento ilustrativo |
| --- | --- |
| Más del 30 % | Funcionamiento normal |
| Más del 20 % y hasta el 30 % | Planificar el regreso |
| Más del 10 % y hasta el 20 % | Buscar la estación |
| Del 5 % al 10 % | Priorizar el acoplamiento |
| Menos del 5 % | Apagado controlado si falla la carga |

La conversación podría explicar el estado físico y las acciones reales del robot. Por ejemplo, si la telemetría y la navegación lo confirman, «Jose, me queda un 18 % de batería. Voy a volver a la base antes de quedarme tirado en mitad del salón». Lux también podría explicar adónde va si se le pregunta durante el regreso.

## Evidencia y próximas mediciones

Separar los requisitos de tracción (cuatro TT y dos Cytron) de los de la Pi 5 y sus periféricos. La batería de tracción figura en [pedidos](purchases.md). La propuesta de UPS con una batería externa adicional para la Pi no tiene validación de carga simultánea ni de autonomía. Una prueba de sensores desde el hub USB no mide la corriente de arranque de los motores.

Anotar modelo real, tensión bajo carga, consumo al arrancar, calentamiento y autonomía cuando se ensaye. Distinguir mediciones de estimaciones. El diagnóstico de la pila de 9 V y la powerboard está en la [ficha del PIR](../experiments/pir-hc-sr501.md).
