# Alimentación y autonomía

**Alcance.** Tracción, Pi 5, autonomía, recarga manual y automática, estación de carga e integración con LuxOS.
**Estado.** 15 de diciembre de 2026 · estudio conceptual desde el PC. Sin selección de batería para la Pi, compra inmediata, implementación ni ensayos de autonomía.

## Objetivos y prioridades del usuario

Lux debe poder volver a una base y recargarse por sí mismo en el futuro. Una hora de funcionamiento del robot entre cargas sería razonable. Al principio se enchufará a mano. Se busca un presupuesto intermedio para el conjunto, incluidos alimentación, cargador, conexiones y montaje. No hay un importe cerrado. Interesa conocer la carga desde LuxOS, mostrarla en el panel y gestionar el apagado.

Primero se probará la plataforma inferior de madera con el mando, la Pico WH y los motores TT, sin depender de la Pi 5. Retomar este estudio cuando esa plataforma funcione y se conozcan mejor el peso y el espacio disponible. Siguen abiertas la incorporación de [motores con encoder](motor-options.md) y la fabricación de los pisos por corte láser o fresado. Antes de filtrar productos, confirmar presupuesto y prioridades de esa etapa.

## Evolución propuesta, sin versiones asignadas

| Etapa | Alimentación | Recarga |
| --- | --- | --- |
| Prototipo de madera | Kavan para tracción, Pico WH para control. Concretar cómo se alimentará la Pico en movimiento | Manual |
| Incorporación de la Pi 5 | Batería independiente gestionada para la Pi y sus periféricos | Cable manual |
| Integración energética | Monitorización de ambas baterías si se mantienen separadas | Conector exterior accesible |
| Autonomía | Gestión energética desde LuxOS | Estación automática |

El boceto local `prototipo.png` (Base · concepto 02, 280 × 200 mm) sitúa la Pi delante, entre los motores, y la Kavan detrás. Una variante subiría la Pi, refrigeración, cámara, audio, micrófono y futuro HAT de IA al segundo piso. Abajo quedarían los cuatro TT, los dos Cytron, la Pico WH y ambas baterías para mantener bajo el centro de gravedad. La huella liberada de 85 × 56 mm es orientativa. Faltan altura, fijaciones, conectores, radios de cable y reparto de masas.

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
