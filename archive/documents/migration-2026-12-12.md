# Consolidación de Lux · 12 de diciembre de 2026

**Alcance.** Trazabilidad de las fuentes anteriores y de la retirada de Engram.
**Estado.** Registro histórico. Para el trabajo diario consulta [organización](../../docs/development/organization.md).

El repositorio partió de 0220bb1 con 53 commits locales aún sin publicar. Se conservó su historial completo y se separó la instalación del árbol de desarrollo. Los dos Markdown independientes coincidían con el plan conversacional y el catálogo de tracción. Las cinco fuentes Python del prototipo conversacional coincidían con la instalación histórica de la Pi. Las fuentes y el script de compilación de LuxVoz coincidían con el ensayo Rust. Pico Clima coincidía en 12 archivos y las instrucciones adicionales de su README se cotejaron con la ficha. Se recuperaron el favicon y los patrones de exclusión locales. Las bases, ejecutables, configuraciones y originales se conservaron fuera del repositorio.

## Cotejo de memoria

Se revisó la exportación de los dos ámbitos, lux-os y perik. Se agruparon 252 entradas de usuario por tema en 11 sesiones, con 26 relaciones entre notas. La tabla clasifica las 29 observaciones, incluidos resúmenes. Los prompts y relaciones sirvieron para distinguir correcciones, cierres y decisiones de propuestas. Se omitieron datos privados, consultas ajenas, diálogos literales y peticiones expresas de no guardar. La exportación privada no es una dependencia de trabajo.

| Referencias originales | Destino o resolución |
| --- | --- |
| 1, 9, 10 | [Identidad](../../docs/personality/identity.md), saludo Lux/Luz, emojis, perfil y [prueba de tono](../../docs/experiments/conversation-tone.md). El lore sigue pendiente. |
| 2, 6, 11, 29 | [Guía de consulta](../../AGENTS.md) e índices. Las instrucciones para reparar hooks y registrar sesiones caducaron al retirar esa integración. |
| 3, 4 | [Arquitectura](../../docs/luxos/architecture.md), preferencia persistente, activación por nombre retirada y relato pendiente. El USB del pulsador era histórico. |
| 5, 25 | [Tracción](../../docs/project/decisions/002-dual-cytron.md), [chasis](../../docs/hardware/chassis.md), pedidos y [GameSir](../../docs/experiments/gamesir-ble-input.md). La prueba de reconexión posterior actualiza el primer timeout. |
| 7, 8 | [PIR](../../docs/experiments/pir-hc-sr501.md) y [LCD](../../docs/experiments/lcd1602-i2c.md). Preservadas mediciones y confirmación visual. |
| 12, 13, 14 | [GPT-Live](../../docs/experiments/gpt-live-voice.md), controles separados y validaciones pendientes. El selector ya existe. |
| 15, 16 | [Compras](../../docs/hardware/purchases.md). Amazon España por defecto. Buscar tornillos no acredita una compra. |
| 17, 18 | [Voz web](../../docs/luxos/conversation-usage.md), control por pestaña, grabación bloqueada, validación Live del usuario, arreglo y [diagnóstico de clásico](../../docs/development/troubleshooting.md). |
| 19, 20 | [MPU-6500](../../docs/experiments/imu-mpu6050.md). Sesgo corregido, tramos y límites de precisión. |
| 21, 22 | [Encoder](../../docs/experiments/rotary-audio.md). Voz simultánea y cierre confirmado por el usuario. |
| 23, 24 | [Diagnóstico](../../docs/development/troubleshooting.md). Señal CSI y arrastre durante guardado. |
| 26, 27 | [Paso a paso](../../docs/experiments/freenove-stepper.md) y [microservo](../../docs/experiments/servo-camera-mount.md). Pruebas cerradas. |
| 28 | [YuNet](../../docs/experiments/usb-face-tracking.md), captura compartida y seguimiento físico aún pendiente. |

El archivo histórico de Git conserva el detalle anterior. Las fuentes de desarrollo se cotejaron con la Pi. El ejemplo TOML, tests, documentos y un detector TypeScript sustituido habían quedado desfasados en la instalación anterior. Los dos ficheros de movimiento de la web solo diferían por líneas finales. Se mantuvo la configuración privada instalada y se verificó la instalación nueva por separado.
