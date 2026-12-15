# Monitorización térmica de Lux

**Alcance.** Sondas de contacto para baterías, motores y electrónica. Posible diagnóstico desde LuxOS.
**Estado.** 15 de diciembre de 2026 · lluvia de ideas a largo plazo desde el PC. Sin compras, montaje, asignación de GPIO ni software. Replantear cuando se conozcan las baterías y motores que llevará Lux.

## Qué interesa medir

La prioridad del usuario son las baterías, especialmente de cara a la [recarga automática](power.md). Más adelante interesa comparar los cuatro motores. También se podrían observar ambos Cytron, reguladores, disipadores, temperatura de la CPU y aire interior como referencia.

Una sonda de contacto mide la superficie donde se fija. La temperatura interna de una celda o un bobinado puede ser distinta y variar antes de que la carcasa lo refleje. La colocación, el aislamiento eléctrico, el contacto térmico y el tiempo de respuesta importan tanto como la precisión del sensor.

## Tecnologías exploradas

| Referencia | Posible uso | Consideraciones |
| --- | --- | --- |
| [Semitec 103JT](https://www.semitec-global.com/products/thermistor_jt/) | NTC plana como las antiguas sondas de PC, de menos de 0,5 mm y 10 kΩ a 25 °C | Dos hilos, divisor de tensión por sonda y conversión de resistencia a temperatura con la curva del modelo. El ±1 % de resistencia nominal no equivale a ±1 °C |
| [DS18B20](https://www.analog.com/en/products/DS18B20.html) | Varios puntos con identificadores individuales en un bus 1-Wire compartido, por ejemplo los cuatro motores | Un GPIO de datos además de alimentación y masa. ±0,5 °C entre −10 y 85 °C. Asociar cada identificador a su posición y probar el bus con motores en marcha |
| [TMP117](https://www.ti.com/product/TMP117) | Medida digital I²C de precisión en puntos concretos, incluso sobre circuito flexible | ±0,1 °C de −20 a 50 °C según fabricante. Comprobar cuánto influye la propia placa en la lectura |

Para ocho NTC se propusieron dos [ADS1115](https://www.ti.com/product/ADS1115) de 16 bits, cada uno con cuatro entradas analógicas respecto a masa. Como ejemplo, uno en 0x48 para los motores y otro en 0x49 para dos baterías y dos drivers. Las direcciones son ilustrativas. Revisar compatibilidad de niveles, direcciones y carga del bus antes de compartir I²C con una IMU. Queda abierta la elección entre Pico, Pi o electrónica dedicada.

## Protección de baterías

Separar la protección física de la telemetría. Para el futuro cargador interesa que pueda suspender la carga por temperatura de la batería aunque Linux se bloquee. Existe esa función en circuitos con entrada para NTC del pack, como muestra este [ejemplo de Texas Instruments](https://www.ti.com/lit/ds/slusau3b/slusau3b.pdf#page=25). Verificarla en el producto concreto, incluido qué mide realmente y cómo responde ante fallo de sonda. Ningún UPS de la comparativa queda validado por este ejemplo.

LuxOS podría leer datos del propio pack o de una sonda independiente. Un indicador en el panel o un aviso de voz no sustituye al corte autónomo. Los límites de carga y descarga se determinarán según las especificaciones del pack y del cargador elegidos.

## Diagnóstico futuro

Mostrar temperatura, tendencia, hora de última lectura y estado de cada sonda en el panel. Distinguir datos ausentes o caducados de temperaturas normales. Comparar motores bajo cargas similares, considerando temperatura ambiente, corriente, velocidad medida por encoders y maniobra.

Si un motor se calienta más de forma persistente, revisar primero la medición y después posibles causas como rozamiento, desalineación o sobrecarga. La diferencia por sí sola no identifica una avería. Lux podría comunicar la observación con sus propias palabras cuando disponga de datos reales.
