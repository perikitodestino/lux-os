# Tracción de Lux · del GameSir a los cuatro motores TT

**Alcance.** Pico WH RP2040, BLE, LUXRC1, dos Cytron MDD3A, cuatro ruedas, programación PWM, primera marcha, calibración sin encoders y diagnóstico.
**Estado.** Primeras maniobras en suelo con cuatro TT, KAVAN y un MDD3A. El mapa de dos drivers sigue previsto.
**Punto de reanudación.** 16 de diciembre de 2026. Pruebas físicas en pausa. En el [montaje temporal](gpio.md) se probó RC50H en RAM. La Pico se desconectó después. Mejor control cerca de los ejes, aún se atasca en diagonales. Ver el registro final y el [estudio de cuatro sectores](../experiments/stick-sectors.md) antes de proponer cambios. El estudio es una hipótesis de escritorio, sin aprobación ni carga en el robot.

## Para retomar en otro chat

Lee [las reglas de Lux](../../AGENTS.md), estas primeras líneas y la sección correspondiente. Si el código o el montaje han cambiado, prevalece la evidencia nueva. Al avanzar, sustituye el punto de reanudación y anota el resultado en el registro final. Ningún ejemplo numérico de calibración es una medida de Lux.

| Necesidad | Ir directamente a |
| --- | --- |
| Saber qué existe, qué representa el coche de la web y de dónde sale cada número | [1. Recorrido de una orden](#recorrido) |
| Colocar y cablear los motores, distinguir izquierda y derecha, verificar batería | [2. Montaje y mapa eléctrico](#montaje) |
| Implementar la salida, los límites y la parada en la WH | [3. Firmware propuesto](#firmware) |
| Ampliar el panel sin perder la simulación | [4. Telemetría](#telemetria) |
| Saber en qué orden probar y cómo volver atrás | [5. Puesta en marcha](#pruebas) |
| Conseguir velocidades parecidas con los TT actuales | [6. Calibración individual](#calibracion) |
| Corregir la trayectoria y aislar averías | [7. Suelo y diagnóstico](#suelo) |
| Registrar resultados o retomar con IMU y encoders | [8. Evolución y registro](#registro) |
| Consultar alternativas para futuras versiones de Lux | [Pololu 25D y 37D con encoder · coste y compatibilidad con los Cytron](motor-options.md) |

**Objetivo de la primera etapa.** Que Lux arranque de forma deliberada, se mueva bajo control del GameSir, gire, se pare y quede inmóvil al perder el mando. Después, reducir las diferencias entre motores y medir si mejora la trayectoria. El primer recorrido controlado es un hito de la [plataforma autónoma](../project/vision.md). El usuario consiguió las primeras maniobras con los TT actuales el 16 de diciembre. Falta cuantificar la parada y la trayectoria.

**Configuración prevista con los dos drivers.** Cuatro TT amarillos con cables, un canal independiente por rueda, dos MDD3A, la Pico WH a cargo de la tracción y el GameSir directo a la WH. El panel permite observar. La Pi 5 puede acompañar para registrar datos, pero el control básico debe seguir funcionando sin servidor, navegador o PC. La Pico 2 W RP2350 se reserva para experimentos. Los TT Yahboom con encoder están pedidos. Los TT amarillos siguen instalados.

**Qué queda abierto.** Verificación de la etiqueta y tensión real de la batería, montaje de los soportes nuevos, sentido de cada motor, frecuencia PWM definitiva, límites, forma de habilitar potencia, tiempos de parada, tolerancia de deriva y coeficientes. Los nombres de módulos y las políticas futuras de esta guía son propuestas para implementar y probar. Consultar [pedidos](purchases.md), [inventario](inventory.md) y [estado por componente](../project/current-state.md) antes de suponer que un dispositivo está conectado.

<a id="recorrido"></a>
## 1. Recorrido de una orden · lo que ya hay

```text
GameSir G7 Pro 8K · modo Android, Bluetooth LE
    → gamepad.py     recibe un informe HID y mantiene el estado del enlace
    → main.py        comprueba enlace y permiso tras centrar
    → drive.py       calcula la intención de las cuatro ruedas      requested
    → wheel_output.py protege cada inversión de sentido            wheels
    → JSON por USB → lux-drive → /api/drive → panel

Ensayo temporal RC50H, ruta independiente del residente
GameSir → gamepad.py → floor_control.py → StickMixer → límite del 50 %
    → rampas por rueda → corrección de sentido → paired_pwm → MDD3A → cuatro TT
```

**Telemetría** es lo que la Pico cuenta sobre lo que está haciendo. **Consigna** es el valor que quiere alcanzar el programa. **PWM** son pulsos eléctricos cuyo tiempo activo se puede regular. Con los TT actuales, la WH conoce los pulsos que ordena y carece de una medida del giro real. Una rueda bloqueada puede aparecer animada en pantalla. El robot también podría moverse mientras el panel muestra «sin señal».

### Código vigente de la Pico

| Fuente | Conducta comprobable |
| --- | --- |
| [gamepad.py](../../luxos/pico/gamepad.py) | Busca el nombre del GameSir, descubre HID y se suscribe a notificaciones. Acepta informes de 10 bytes de la conexión y características conocidas. Guarda `report`, `report_at`, `phase`, `link_id` y errores. Al reiniciar la búsqueda vacía el informe. |
| [main.py](../../luxos/pico/main.py) | Llama a `pad.poll` y duerme 5 ms por vuelta. Calcula y publica cuando han pasado al menos 40 ms, unos 25 Hz nominales. Al cambiar de enlace o salir de `connected` desarma. Para armar necesita un informe con ambos ejes izquierdos centrados. No inicializa ninguna salida de motor. |
| [drive.py](../../luxos/pico/drive.py) | `axis` centra en 128 con zona muerta inclusiva 118–138 y reescala cada mitad. `mix` combina dirección X y avance −Y. Entrega enteros entre −100 y +100. B fuerza cuatro ceros. |
| [wheel_output.py](../../luxos/pico/wheel_output.py) | Cuatro instancias de `WheelOutput` conservan sentido, magnitud, tiempo a cero y rampa individual. Así una rueda puede cambiar de sentido mientras otra continúa avanzando. |

Los dos primeros bytes son X e Y del stick izquierdo. El panel dibuja el derecho con los bytes 2 y 3. En el byte 5, contando desde cero, A usa `0x01`, B `0x02`, X `0x08` e Y `0x10`. Hoy solo B altera la marcha. Soltar B con el stick desplazado puede volver a solicitar movimiento. El rearme tras desconexión y el comportamiento al soltar B son casos distintos.

La mezcla en marcha reduce el lado interior de la curva. En retroceso intercambia los lados para respetar el sentido de giro. Con avance pequeño funde progresivamente el pivote y la curva mediante `p²(3−2p)`, donde `p = min(1, |avance| / 0,40)`. El 40 % se refiere al eje ya normalizado. `rotate` y `turn` nombran qué parte domina la mezcla. Para saber lo que hará cada rueda, leer sus cuatro signos.

### Ejemplos calculados con el código local

Siempre en orden **FL, FR, RL, RR** mirando desde arriba y orientado hacia el frente de Lux. Positivo significa avanzar en el suelo. Valores de `requested` con permiso y sin B salvo la última fila.

| X, Y crudos | Modo | FL | FR | RL | RR |
| --- | --- | ---: | ---: | ---: | ---: |
| 128, 128 | idle | 0 | 0 | 0 | 0 |
| 128, 68 | forward | 42 | 42 | 42 | 42 |
| 128, 0 | forward | 100 | 100 | 100 | 100 |
| 128, 255 | reverse | −100 | −100 | −100 | −100 |
| 205, 38 | turn | 68 | 29 | 68 | 29 |
| 255, 0 | turn | 100 | 0 | 100 | 0 |
| 0, 0 | turn | 0 | 100 | 0 | 100 |
| 255, 128 | rotate | 100 | −100 | 100 | −100 |
| 0, 128 | rotate | −100 | 100 | −100 | 100 |
| 255, 100 | rotate | 72 | −67 | 72 | −67 |
| 255, 255 | turn | 0 | −100 | 0 | −100 |
| 255, 0 con B | brake | 0 | 0 | 0 | 0 |

**Inversión real del cálculo.** Si una rueda está a +100 y se pide −100, con ciclos exactos de 40 ms se obtiene esta secuencia. El primer valor es el estado de partida.

```text
+100 → +84 → +68 → +52 → +36 → +20 → +4 → 0 → 0 → −16 → −32 → −48 → −64 → −80 → −96 → −100
```

Hasta 16 puntos por ciclo, 400 puntos/s. El primer cero llega a los 280 ms y el primer valor negativo a los 360 ms. El código limita el tiempo computado a 40 ms por actualización. Con retrasos el proceso puede durar más. Si llega una petición de cero, el valor se hace cero en la siguiente actualización, incluso durante la rampa. La espera protege la inversión y no demuestra que la rueda haya dejado de girar. Desde el 16 de diciembre la fuente del PC limita también la subida desde reposo a 16 puntos por ciclo de 40 ms.

El [ensayo GameSir](../experiments/gamesir-ble-input.md) incluye pérdida de conexión y confirmación del usuario al reconectar con el stick desplazado. La barrera de centrado se vio en el coche virtual. Falta cronometrar el corte real desde la pérdida de radio hasta la detención mecánica.

<a id="montaje"></a>
## 2. Montaje y mapa eléctrico

### Fase 0 · qué mirar al abrir los paquetes

- Identificar las dos placas por la serigrafía **MDD3A** y cotejar la revisión con el manual. Registrar lo que ha llegado. Si falta un driver, se puede preparar el lado disponible y dejar el otro sin habilitar.
- Leer la etiqueta de la batería, química, celdas, tensión nominal y máxima cargada, polaridad del conector y capacidad de descarga documentada. Anotar en [alimentación](power.md) la tensión medida en vacío y, más adelante, bajo carga. Los mAh por sí solos describen capacidad.
- Separar la alimentación lógica de la WH de la potencia de los motores. Para la primera prueba la WH puede ir por USB y los MDD3A por su línea de tracción. Antes de encender, verificar masas, aislamiento, conexión firme y un corte de potencia de tracción accesible sin depender de software.
- Marcar el frente del tablero, izquierda y derecha del robot. Asignar un identificador permanente a cada motor, por ejemplo T1…T4. Registrar su posición por separado. Si se intercambian motores para diagnosticar, se podrá seguir la pieza.
- Comprobar los TT con cable recibidos antes de usar cualquier dato de otro modelo. La [ficha de ElectroHobby](https://www.electrohobby.es/motor-dc/265-motor-tt-con-cables.html) indica 3–6 V, 1:48, 100 rpm y 180 mA **en vacío** a 6 V. Son datos de catálogo. Falta corriente de bloqueo, par útil para esta carga y dispersión entre unidades. Evitar extrapolar los datos de los Funduino o de una prueba de USB.

### Madera, soportes y alineación

El primer conjunto quedó atornillado a madera con el soporte compacto. El usuario encontró los puntos de taladro difíciles de trasladar y alguna cabeza hundida. Se observó juego en el eje del TT incluso sin rueda. También se comunicó deslizamiento de la goma sobre la llanta. Son tres causas distintas de una trayectoria irregular.

1. Con la tracción desconectada, presentar una [escuadra en L](https://funduino.com/es/products/soporte-de-aluminio-para-motoresreductores-tt-con-material-de-fijacion-para-chasis) con un motor y su rueda. Comprobar separación de agujeros, paso del eje interior, hueco de tuercas y cable. Orientar el pie accesible hacia el centro si lo permite la tabla. Comparar la altura del eje con el montaje anterior antes de mezclar soportes.
2. Trazar una referencia longitudinal común y dos líneas perpendiculares para los ejes delantero y trasero. Alinear los **centros de eje** de izquierda y derecha con cada línea. Comprobar distancias al borde, paralelismo de ruedas y diagonales entre centros. Evitar copiar la posición del primer taladro si la rueda ya quedó torcida.
3. Inmovilizar la escuadra, marcar a través del pie y retirar el conjunto para taladrar. Probar primero un anclaje, volver a presentar y comprobar las marcas restantes. En madera blanda, una arandela plana del tamaño adecuado reparte la presión. Revisar que la cabeza no siga hundiéndose al apretar y que quede rosca útil para la tuerca.
4. Con las cuatro montadas, comprobar en superficie plana que apoyan sin balanceo. Verificar holgura rueda–tabla durante todo el desplazamiento lateral del eje. Sujetar los cables sin tensión en las soldaduras y sin invadir las ruedas. Marcar goma y llanta con una raya continua para detectar si después se desplazan entre sí. Registrar qué eje desliza longitudinalmente y cuál cabecea al inclinar la rueda.

### Orden del programa y de los cables

El [mapa GPIO aprobado](gpio.md) agrupa por **driver**. Esta tabla lo cruza con el **orden de los arrays del programa**. Si cambia el mapa, actualizar también este cruce y las pruebas. USB de la WH arriba. Los números entre paréntesis son los pines físicos.

| Índice | Posición | Placa y motor | Entrada A | Entrada B | Grupo PWM del RP2040 |
| ---: | --- | --- | --- | --- | --- |
| 0 · FL | Delantera izquierda | Izquierda M1 | M1A ← GP10 (14) | M1B ← GP11 (15) | 5 |
| 1 · FR | Delantera derecha | Derecha M1 | M1A ← GP21 (27) | M1B ← GP20 (26) | 2 |
| 2 · RL | Trasera izquierda | Izquierda M2 | M2A ← GP12 (16) | M2B ← GP13 (17) | 6 |
| 3 · RR | Trasera derecha | Derecha M2 | M2A ← GP19 (25) | M2B ← GP18 (24) | 1 |

```text
                     FRENTE
                FL 0       FR 1
              izq. M1     der. M1

                RL 2       RR 3
              izq. M2     der. M2
                      ATRÁS
```

El cableado de la derecha tiene GP descendentes. Un canal A del **Cytron** puede corresponder al canal B del generador PWM del **RP2040**. Configurar por GPIO según la tabla. Ordenar numéricamente los pines introduciría errores. El driver izquierdo recibe posiciones 0 y 2, el derecho 1 y 3. Probar una sola posición distinta de cero descubre permutas que pasarían inadvertidas en una recta.

- **Señales.** Cabecera de control del Cytron izquierdo a GND físico 18 de la WH y derecho a GND físico 23. Los cuatro cables de señal por placa van a las entradas de la cabecera. Los ocho GPIO son de lógica de 3,3 V. Mantener GP26 y GP27 libres para la IMU según el mapa.
- **Potencia.** Cuando se haya validado la fuente, distribuir positivo y negativo en paralelo a las entradas de alimentación de ambas placas respetando la serigrafía. Los retornos de corriente de motor van por el cableado de potencia. Evitar que circulen por la Pico o una protoboard. La salida `5V0` de cada driver queda libre con la Pico alimentada por USB.
- **Motores.** Cada par de cables de un TT termina en las dos bornas de salida de su canal. La cabecera de lógica y las bornas de motor comparten nombres A/B. Comprobar el tipo de terminal y que la borna sujete conductor, sin extremos sueltos. Un terminal Dupont del cable original puede requerir adaptación mecánica para esa borna. Cambiar conexiones sin alimentación.

### Límites que determinan la primera prueba

Según el [manual MDD3A de Cytron, tablas de características y de entradas](https://cdn.robotshop.com/media/c/cyt/rb-cyt-260/pdf/cytron-3a-4-16v-dual-channel-dc-motor-driver-datasheet.pdf), la placa admite 4–16 V, 3 A continuos por canal y picos de 5 A durante menos de 5 s. Su nivel alto admite 3,3 V y la frecuencia PWM llega a 20 kHz. Estos límites describen al driver. Sus pulsadores de prueba accionan el canal a plena velocidad y eluden los límites del firmware.

**Antes de aplicar potencia directa a estos TT**, comprobar que la línea de tracción prevista se mantiene en el intervalo común de 4–6 V, incluida la batería recién cargada. Si queda fuera o falta identificar la fuente, resolver primero la alimentación adecuada y documentarla. Un límite de PWM reduce el tiempo activo, pero durante cada pulso se sigue aplicando aproximadamente la tensión de la línea. No dar por resuelto un exceso de tensión con un porcentaje. Verificar corriente de arranque, sección y capacidad de conectores, protección y caída de tensión con la carga progresiva. Evitar ensayos de bloqueo deliberado.

| A | B | Comportamiento del MDD3A alimentado |
| --- | --- | --- |
| 0 | 0 | Frenado eléctrico elegido para orden cero |
| PWM | 0 | Sentido eléctrico A durante el pulso, freno en el tramo bajo |
| 0 | PWM | Sentido eléctrico B durante el pulso, freno en el tramo bajo |
| 1 | 1 | También freno según el manual. No se necesita en la estrategia propuesta. |

El sentido mecánico depende del montaje y la polaridad. Un cero en ambas entradas produce frenado, por lo que la rueda interior a cero en una curva cerrada puede arrastrar. **Cero eléctrico, rueda detenida y alimentación cortada son estados diferentes.** Verificarlos por separado.

<a id="firmware"></a>
## 3. Firmware propuesto · de la orden protegida al motor

### Cambios por archivo

Mantener la mezcla independiente del hardware. La simulación y el robot deben usar las mismas decisiones de conducción, con una única ruta de escritura física. Los nombres nuevos que siguen identifican trabajo pendiente.

| Archivo | Cambio previsto y criterio |
| --- | --- |
| [gamepad.py](../../luxos/pico/gamepad.py) | Conservar el emparejamiento probado. Exponer una instantánea coherente de enlace, generación, informe y hora. Medir el tiempo desde la pérdida hasta que se procesa el evento. Ante desconexión invalidar la orden antes de empezar operaciones BLE que puedan demorarse. |
| [drive.py](../../luxos/pico/drive.py) | Mantener los signos, la zona muerta y la interpolación. Una rueda lenta se corrige después de la mezcla. |
| [wheel_output.py](../../luxos/pico/wheel_output.py) | Mantener los cuatro estados independientes. Probar también el límite de subida desde reposo y las inversiones cuando el PWM real vaya retrasado respecto a la consigna. |
| `luxos/pico/motor_config.py` · nuevo | Tabla por nombre, índice, GPIO A/B, inversión, pieza montada y límites. Calibración por sentido. Perfil de simulación por defecto y versión de configuración. Fallar a estado deshabilitado ante datos incompletos o incoherentes. |
| `luxos/pico/motor_control.py` · nuevo | Cálculo puro de habilitación, límites, conversión y parada. Probar en Windows con reloj y salidas simulados. Sin imports de `machine`. |
| `luxos/pico/mdd3a.py` · nuevo | Adaptador de hardware. Único propietario de los ocho PWM. Inicializar a cero, escribir cada par, detener todos incluso ante fallo parcial y liberar recursos de forma controlada. Sin BLE, mezcla ni decisiones de navegación. |
| [main.py](../../luxos/pico/main.py) | Coordinar primero control y corte, después publicación por USB. Inicializar la salida segura antes del enlace. Evaluar el permiso en cada vuelta. Mantener el ritmo de cálculo separado de la cadencia del JSON. |
| [deploy_pico.py](../../deploy/pico/deploy_pico.py) | El manifiesto `MODULES` solo incluye hoy `drive.py`, `gamepad.py`, `wheel_output.py` y `main.py`. Incorporar los módulos que realmente se creen, instalar dependencias antes de `main.py` y actualizar la [guía de recuperación](../installation/pico.md) y pruebas del manifiesto. |
| [Pruebas de cálculo](../../tests/pico/test_wheels.py) y nuevos casos en `tests/pico/` | Simular salidas, reloj, reconexión y fallos sin abrir USB. La misma batería de casos debe comprobar el vector lógico y los ocho valores eléctricos. |

### Tres perfiles de trabajo propuestos

1. **Simulación.** Perfil por defecto de desarrollo. Calcula y publica. No genera pulsos de marcha. Antes de pasar desde otro perfil, detener y deshabilitar todas las salidas. En una instalación cableada verificar el estado de reposo en los pines.
2. **Prueba individual.** Selección explícita de un solo canal, sentido, límite bajo y duración máxima local. Salida cero en los otros tres. Cada pulso necesita una acción deliberada, termina por plazo o al cancelar, vuelve a cero y no se repite al mantener la orden ni al reiniciar. Esta prueba forma parte de la integración de la WH del robot.
3. **Conducción.** Cuatro canales autorizados solo tras superar los ensayos individuales. El perfil puede persistir, pero el permiso momentáneo de marcha se pierde en cada arranque, fallo o cambio de enlace. Proponer al usuario el gesto para habilitar antes de asignar otro botón. El LED o pulsador de pruebas antiguos no son requisitos.

Ningún perfil debe mover una rueda por el mero hecho de conectar la batería, arrancar la WH, abrir la web o iniciar `lux-drive`. Si se desconecta y vuelve a conectar la potencia mientras sigue viva la WH, esta podría desconocerlo. Antes de restituir potencia, comprobar salida nula y desarme. Para detectarlo automáticamente haría falta una señal verificable de presencia de alimentación.

### Política de parada y rearme

| Suceso | Hoy | Para potencia real |
| --- | --- | --- |
| Arranque, búsqueda, enlace nuevo | `armed=False` hasta ver neutro | Ocho salidas a cero desde la inicialización, vaciar demandas previas y exigir informe de la nueva conexión. |
| Reconexión con stick desplazado | `await-neutral` | Mantener cero, exigir ambos ejes centrados y un movimiento posterior. Confirmar que no se reutiliza el informe antiguo. |
| Stick centrado | `requested` y `wheels` a cero al actualizar | Mantener corte inmediato de la demanda. No sostener un mínimo de arranque. |
| B | Mientras esté pulsado, `brake` | Darle máxima prioridad. Se propone probar el rearme en neutro tras soltar B. Hoy no existe ese enclavamiento. |
| BLE perdido, error de lectura o cambio de generación | Desarma al observarlo en el bucle | Cortar los cuatro canales en cuanto se detecte, antes de reconectar o imprimir. Invalidar entradas anteriores. |
| Informe inmóvil o ausente | Puede conservar indefinidamente el último mientras haya enlace | Caracterizar los mensajes periódicos antes de definir caducidad. Ante pérdida de validez demostrada o fin de permiso, cortar y exigir rearme. |
| Excepción, ejecución interrumpida, bucle bloqueado | Sin etapa de potencia | Parada en salida normal y en `finally`, supervisor local para bloqueo, corte físico accesible y comprobación de reinicio con ruedas elevadas. |
| Pi, web o USB de datos caídos | Se pierde la vista | El mando directo permanece bajo control local. El cable USB también puede alimentar la WH. Probar por separado caída del lector y pérdida de alimentación de la controladora. |

**El caso difícil es mantener el stick quieto.** El GameSir puede notificar solo cambios. `age` mide la edad del último informe HID. Ni un JSON reciente ni un `link=connected` acreditan por sí solos que siguen llegando entradas. Registrar los intervalos en neutro, aceleración mantenida, pequeñas variaciones y pérdida brusca. Comprobar qué notificación o consulta BLE confirma que el mando continúa vivo y cuánto tarda en fallar. Un plazo arbitrario sobre `age` podría cortar rectas legítimas. Si no se puede demostrar una pérdida acotada, limitar la prueba a pulsos temporizados y resolver el permiso de marcha antes de permitir avance continuo en suelo.

**Otro caso es bloquear la propia WH.** La escritura del USB, una excepción o una operación BLE larga no deben dejar indefinidamente el último PWM activo. Separar control y publicación también exige probar que la salida de datos no bloquea la parada. Si se usa [`machine.WDT`](https://docs.micropython.org/en/latest/library/machine.WDT.html), alimentarlo después de una vuelta de control válida. Un desarme correctamente atendido también es una vuelta válida. Medir plazos en el firmware instalado, comprobar el estado de los GPIO durante reset y permitir recuperación del dispositivo. El supervisor del bucle por sí solo no detecta un HID congelado con el programa todavía funcionando.

### Cómo obtener una prueba repetible sin otro pulsador

Propuesta para el perfil individual, pendiente de acordar con el usuario. Permitir que el propio GameSir lance una orden conocida en la WH. Así dos mediciones de una misma rueda usarían el mismo porcentaje incluso si el stick resulta difícil de mantener fijo. Se puede implementar sobre informes ya disponibles, sin inventar botones físicos ni convertir la API web de lectura en un mando remoto.

| Estado propuesto | Condición de entrada y salida |
| --- | --- |
| Bloqueado | Al arrancar o reconectar, esperar informe neutro con A y B sueltos. Descartar pulsaciones antiguas. |
| Selección | Mostrar rueda, sentido, porcentaje, duración y límite. X podría cambiar de rueda e Y de sentido, solo con salida cero y contando transiciones de pulsado. Usar una tabla corta de niveles autorizados y fijar inicialmente uno solo. |
| Pulso | Tras confirmar la selección, solo un nuevo flanco de A permite empezar. Mantener A debe ser necesario, pero el plazo local siempre manda. B, soltar A, mover el stick, perder permiso o vencer el plazo cancelan. No cambiar parámetros en marcha. |
| Terminado | Registrar causa, duración y máximo aplicado. Bloquear la repetición hasta soltar, volver a neutro y solicitar otra prueba. Cualquier fallo devuelve al estado bloqueado. |

El primer pulso sirve para identificar la rueda. Para medir vueltas se necesita otra serie autorizada más larga con un tramo estable. Definir tiempos máximos independientes para ambas series. Guardar para cada ensayo un identificador, la selección y los instantes reales de arranque, estabilización de la orden y corte. Si se usa la web para confirmar la selección, aplazar el ensayo si la indicación está caducada o incompleta. El corte sigue siendo local. El perfil de conducción debe ignorar estos atajos.

### Flujo del cálculo y escritura

Pseudocódigo de diseño. Los identificadores son conceptuales. Mantener `requested` y `wheels` para poder comparar con la simulación anterior.

```text
iniciar salidas en estado seguro, sin permiso
en cada vuelta:
    procesar eventos, comprobar permisos, plazos y enlace
    si hay fallo o parada prioritaria:
        ordenar A=B=0 a los cuatro canales ahora
        cancelar cualquier impulso y rampa pendientes
        guardar el último sentido físico y el instante real de cero
        desarmar cuando corresponda
    si toca calcular y se permite conducir:
        requested = mezcla del GameSir
        wheels = protección por rueda de la consigna
        para cada posición en FL, FR, RL, RR:
            convertir wheels[i] con la curva de esa pieza y sentido
            aplicar límite de prueba, subida progresiva y guarda de inversión real
            convertir el signo de avance a polaridad eléctrica según invert[i]
        validar los cuatro resultados antes de escribir en hardware
        aplicar, o detener todos si alguno falla
    si toca publicar:
        enviar una instantánea del resultado y del motivo de parada
```

- Usar `ticks_diff` y `ticks_add` para diferencias de tiempo y plazos. Revisar la prioridad de corte antes y después de llamadas que puedan tardar. No dormir 80 ms bloqueando las otras ruedas.
- El límite de subida actúa sobre la **magnitud física**. Una parada, una petición nula y una reducción del máximo tienen prioridad. Si una corrección pide 35 % y el máximo de ensayo es 25 %, manda 25 %. Nunca aumentar una orden nula para vencer rozamiento.
- La pausa de inversión se cuenta desde que **el canal ha llegado a cero**. Si la conversión posterior retrasa el cero, conservar el último signo aplicado y verificar el tiempo restante. Evitar sumar dos pausas completas sin necesidad. Cambiar de perfil o desarmar no debe borrar el recuerdo de una inversión reciente.
- La protección por rueda también importa en un giro. Por ejemplo, al pasar de `[50,50,50,50]` a `[50,-50,0,20]`, la primera actualización actual produce `[50,34,0,20]`. La delantera derecha todavía avanza hacia cero, la trasera izquierda ya está parada.

### De porcentaje a señales A y B

La [referencia RP2 de MicroPython](https://docs.micropython.org/en/latest/rp2/quickref.html#pwm-pulse-width-modulation) describe `machine.PWM` y `duty_u16`. En el [RP2040, tabla 2](https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf), cada par elegido comparte frecuencia y admite dos ciclos de trabajo. Usar una frecuencia común fija dentro del rango del MDD3A. **10 kHz** es una propuesta inicial de ensayo, sujeta a ruido, comportamiento a baja velocidad y calentamiento. Registrar la frecuencia efectiva antes de calibrar. Los 25 Hz de telemetría son independientes.

Ejemplo de referencia para una función pura. Recibe un entero con signo ya limitado a la salida, en puntos porcentuales. La autorización y el límite de ensayo se aplican antes. Probar sin `machine`.

```python
def pwm_pair(percent, inverted):
    if type(percent) is not int or not -100 <= percent <= 100:
        raise ValueError("invalid motor command")
    if type(inverted) is not bool:
        raise ValueError("unknown motor polarity")
    electrical = -percent if inverted else percent
    duty = (abs(electrical) * 65535 + 50) // 100
    return (duty, 0) if electrical > 0 else (0, duty)
```

Con +25 e inversión desactivada se obtiene `(16384, 0)`. Con −25, `(0, 16384)`. Con cero, `(0, 0)` siempre. Validar todas las configuraciones antes de armar. Crear los PWM a ciclo cero y conservar los objetos. Para una orden válida, poner a cero la entrada que debe quedar inactiva antes de escribir en la activa. Cambiar de sentido solo después de cumplir la guarda temporal. En una excepción de escritura, intentar el corte de todos los pares aunque uno falle y bloquear el rearme hasta revisar la causa. No confundir liberar el periférico con garantizar nivel bajo. Verificar los pines en arranque, parada y salida al REPL.

<a id="telemetria"></a>
## 4. Telemetría · cómo ver qué ha ocurrido

El [contrato actual LUXRC1](../luxos/protocols/drive.md) es la referencia de campos vigentes. La Pico envía una línea con el prefijo `LUXRC1 ` y JSON. El [lector de la Pi](../../luxos/pi5/modules/movement/read_drive.py) abre el puerto USB exclusivo, acepta `wheels` con cuatro enteros de −100 a 100 y añade `timestamp` al recibir. Selecciona la última línea válida disponible y sustituye `$XDG_RUNTIME_DIR/lux-drive/latest.json`. Conserva como máximo 1024 bytes pendientes de una línea incompleta.

La [API de Astro](../../luxos/web/src/pages/api/drive.ts) descarta muestras con antigüedad de 750 ms o más. El [panel React](../../luxos/web/src/components/DrivePanel.tsx) espera 55 ms entre consultas con telemetría y 800 ms sin ella. Cancela a los 650 ms y pausa las consultas en segundo plano. Por diseño se pueden perder estados breves en la vista. `timestamp` mide recepción en Linux, `age` mide antigüedad del HID en la WH. La interfaz puede actualizarse mientras `age` crece.

**Límite del simulador actual.** Las cuatro animaciones individuales usan `wheels`, pero la posición y el ángulo salen de los dos primeros valores. El botón «Centrar coche» modifica la representación gráfica. Al independizar motores, etiquetar la trayectoria como estimada. Para visualizar consignas por lado se pueden promediar FL con RL y FR con RR. No usar el promedio de PWM calibrados para inferir deriva. Una rueda rápida puede necesitar menos PWM precisamente para ir recta.

### Extensión compatible propuesta

| Campo | Qué permitiría distinguir |
| --- | --- |
| `requested`, `wheels` · conservar | Intención antes de la protección y consigna tras la rampa. |
| `armed` · conservar | Permiso lógico del mando tras ver neutro. Puede ser verdadero en simulación. |
| `profile`, `enabled`, `stop_reason` | Perfil seleccionado, permiso efectivo de salida y causa de bloqueo. El programa puede habilitar salidas aunque la batería esté desconectada. |
| `applied` | Cuatro porcentajes firmados en sentido del chasis tras ajuste, límite y guarda. Publicar tras escribir. Cuatro ceros si está confirmado el corte y `null` si se desconoce el estado tras un fallo. |
| `seq`, `dt_ms`, `link_id` | Orden de muestras, intervalo real entre cálculos y generación de enlace para detectar saltos y reconexiones. |
| `rpm` · futuro | Con encoders validados, medida por posición. Ausente o `null` cuando no haya medición. |

Ejemplo hipotético de lo que tendría sentido ver en una recta estabilizada con calibración. Solo se muestran algunos campos.

```json
{"requested":[50,50,50,50],"wheels":[50,50,50,50],"applied":[48,50,46,49],"profile":"drive","enabled":true,"rpm":null}
```

La segunda rueda recibe más que la tercera. Eso solo indica qué compensación se aplicó. Para diagnosticar una rueda invertida, añadir en la vista técnica el identificador de motor, la inversión y el par A/B de cada salida. Distinguir «calculado», «enviado por la WH» y «medido». Si la Pi recibe firmware antiguo, indicar que `applied` no está disponible. Conservar `LUXRC1` si los cambios son aditivos, validar los campos opcionales en Python y TypeScript y comprobar el tamaño de trama partida. Si cambia el significado de `wheels`, versionar el protocolo y migrar los dos extremos juntos.

**Para medir tiempos**, instrumentar en la WH los instantes de recepción de evento, decisión de corte y escritura a cero. Recoger una ventana corta en RAM o en el lector existente antes de descartar líneas. Para el tiempo físico usar observación externa, por ejemplo vídeo del mando y rueda en la misma toma. No abrir una segunda sesión sobre el puerto ocupado ni deducir la latencia de frenado mirando cuándo se detiene el dibujo.

<a id="pruebas"></a>
## 5. Puesta en marcha · avanzar con una evidencia por fase

La fase 0 es la inspección de la sección 2. Se puede avanzar en software sin tener ninguna placa conectada. Los ensayos físicos se coordinan con el usuario, indicando qué rueda se moverá, hacia dónde, durante cuánto tiempo y cómo parar. Esperar su señal antes de cada serie. Si pide parar, terminar el movimiento y confirmar el corte. El usuario decide cuándo se cierra el ensayo.

### Fase 1 · Windows, sin conectar hardware

Desde la raíz del repositorio en PowerShell, comprobar el punto real de partida.

```powershell
git status -sb
git log -1 --oneline -- luxos/pico
$env:PYTHONPATH = 'luxos/pico'
python -m unittest discover -s tests/pico -v
python tools/check_docs.py
```

El 12 de diciembre de 2026 pasaron los dos casos de [test_wheels.py](../../tests/pico/test_wheels.py). En una comprobación adicional en Windows se recorrieron los 65.536 pares X/Y con y sin B. Se verificaron longitud, enteros, rango, igualdad delantera/trasera por lado en la mezcla y cuatro ceros al frenar. Se ensayaron también 60.000 inversiones con magnitudes de 1 a 100, ambos signos y pasos fijos de 5, 17 y 40 ms. Se comprobó el intervalo a cero antes del signo opuesto y la cancelación inmediata por cero. Estas comprobaciones adicionales se ejecutaron aparte del conjunto versionado. No se conectó hardware en esta revisión.

**Regresiones a añadir junto al firmware.**

| Caso | Condición de aceptación |
| --- | --- |
| Mapa y manifiesto | Cuatro posiciones distintas, ocho GPIO únicos en orden aprobado, configuración completa, dependencias instaladas y `main.py` al final. |
| PWM simulado | Probar −100…+100 con y sin inversión. Nunca activar ambos sentidos, comprobar cero exacto y valor máximo 65535. Rechazar configuraciones y valores inválidos. |
| Independencia | Activar un índice cada vez, invertir uno mientras otro acelera y los demás paran. Verificar las ocho entradas, incluidos GP21/20 y GP19/18. |
| Límites | Desde reposo a máximo, curva con rueda interior a cero, marcha lenta, saturación, mínimo de arranque, cancelación, inversión interrumpida y doble inversión rápida. Comprobar la pausa en la salida final. |
| Mando | Arranque con stick desplazado, B durante una inversión, pérdida y nueva conexión sin neutro, informe antiguo, silencio prolongado, entrada malformada y error de descubrimiento. |
| Tiempo y fallos | Avance irregular de reloj, vuelta del contador, bucle demorado, USB sin lector, excepción tras escribir un canal, reinicio y fin del pulso individual. El perfil de pruebas no debe repetir pulsos solo. |
| Transporte | Tramas antiguas, nuevas, partidas y corruptas. Verificar que la vista distingue cero, desconocido y muestra vencida. Si se modifica el panel, comprobar los cuatro canales con datos asimétricos y ejecutar las [pruebas web](../development/testing.md). |

### Fase 2 · WH identificada y tracción sin alimentación

1. Confirmar físicamente qué placa está en el PC o la Pi y cruzar el identificador USB estable con la referencia local. Seguir [identificación y despliegue de la Pico](../installation/pico.md). **Solo WH con RP2040 para Lux.** Si aparece la RP2350 de banco, parar. Si hay dudas, preguntar antes de abrir REPL, parar servicios o escribir. Una ruta `ttyACM0` o un COM no bastan.
2. Comprobar la revisión presente en Windows, la copia en la Pi si se usa para instalar y el manifiesto esperado. Registrar el propietario del puerto y el estado de `lux-drive`. No tocar voz, configuración Wi-Fi, servicios del banco ni otros proyectos.
3. Con la potencia de tracción desconectada, guardar copia verificable de los archivos que se vayan a reemplazar. Mantener el despliegue por manifiesto y SHA-256. El instalador comprueba el chip después de abrir la consola, así que la identificación previa continúa siendo necesaria. Usar el procedimiento de la guía de instalación, con el perfil de simulación primero.
4. Confirmar arranque y ausencia de órdenes de potencia. Probar GameSir, centrar, mover y pulsar B. Contrastar las muestras con la tabla de la sección 1. Comprobar en el modo de salida sin motores que los pines están a cero al iniciar, parar y reiniciar. Un multímetro puede mostrar un valor medio, pero no demuestra la ausencia de pulsos breves. Registrar el método y lo que queda sin medir.
5. Con el lector ya restaurado, se puede observar desde la Pi sin disputar la consola, usando el mismo usuario de servicio.

```sh
systemctl --user is-active lux-drive
cat "$XDG_RUNTIME_DIR/lux-drive/latest.json"
journalctl --user -u lux-drive -n 25 --no-pager
```

En el navegador del panel, consultar `/api/drive` del mismo origen. Revisar la actualidad de `timestamp` y la fase de enlace. El archivo puede faltar si el lector no tiene la WH. Un panel sin datos no concede permiso para asumir que las salidas están a cero.

### Fase 3 · un canal físico, ruedas libres

- Sujetar el chasis con las ruedas al aire y despejar ropa, dedos y cables. Confirmar cómo cortar la potencia. Elegir FL, izquierdo M1, como primer caso si está disponible. Conectar un solo TT con todo apagado. Comprobar de nuevo bornas y alimentación. Mantener el resto inhibido.
- Con la WH ya en reposo verificado, aplicar potencia al driver. Debe permanecer parado al encender. Si hay movimiento inesperado, cortar antes de investigar. Evitar los botones de la placa para la primera prueba limitada.
- **Propuesta inicial**, ajustable tras revisar la fuente. Un pulso de 200 ms con techo del 15 % y final local automático. No es un valor de arranque conocido. Si no gira, comprobar LED del canal, roce, conexiones, tensión y respuesta. Con el motor frío y libre, repetir de forma deliberada en pasos de 5 puntos con pausas. Si zumba sin girar, se calienta o cae la alimentación, interrumpir. Evitar mantenerlo calado o subir hasta el máximo por rutina.
- Confirmar posición, polaridad y parada. En avance, la banda de rodadura en la parte superior se desplaza hacia el frente del robot. Mirar desde fuera produce sentidos visuales opuestos a izquierda y derecha. Si la rueda gira al revés, registrar `inverted` para esa pieza o cambiar su polaridad con la fuente desconectada. Usar una única corrección.
- Desde el reposo, repetir hacia atrás y registrar. Verificar parada anticipada por cancelación y por pérdida de permiso. Pasar al canal siguiente solo después de comprobar que las demás ruedas permanecen inmóviles. Repetir FR, RL, RR y guardar el mapa real.

### Fase 4 · cuatro ruedas elevadas y GameSir

| Acción coordinada | Qué hay que observar |
| --- | --- |
| Arrancar con stick hacia delante y luego centrar | Todas quietas. Solo un movimiento posterior y autorizado inicia marcha. |
| Avance y retroceso suaves desde cero | Las cuatro empujan en el sentido lógico. Comprobar consumo conjunto y reinicios. |
| Curvas graduales, giro con un lado a cero y pivote a potencia limitada | Se reduce el lado interior, se respeta el cero y los sentidos opuestos aparecen únicamente cuando la mezcla los pide. |
| B y vuelta a neutro | Medir hasta salida cero y hasta rueda quieta. Verificar qué ocurre al soltar B con el stick aún desplazado según la política implementada. |
| Invertir progresivamente y después pedir cambio directo a baja potencia | Registrar última salida positiva, primer cero, primer pulso negativo y movimiento real. Si la rueda aún gira rápido al invertir, revisar la pausa y la rampa. |
| Desactivar BLE en el mando manteniendo algo de avance, después reconectar sin soltar el stick | Medir la demora. Cuatro ceros al detectar pérdida, sin arranque al reconectar, centrar y mover de nuevo para reanudar. Repetir con pérdida durante giro. |
| Mantener una posición estable y después soltar | Comparar edad HID y nueva orden. Comprobar que una orden vieja no queda retenida indefinidamente ante fallo. |
| Cerrar panel o detener solo la lectura en una prueba coordinada | La parada por mando sigue siendo local. Verificar que el USB sin consumidor no bloquea la WH. Probar el reinicio de la controladora de forma controlada y verificar que no arranca sola. |

**Antes del suelo**, acordar el límite de velocidad de prueba y el tiempo o distancia de parada admisibles para el espacio disponible. Medir varias repeticiones y registrar el peor caso, además del típico. Si hay movimiento espontáneo, demora sin acotar, pérdida del corte o una rueda de sentido dudoso, continuar con ruedas elevadas y diagnosticar. El ensayo del coche virtual por sí solo no cumple este criterio.

### Recuperación si algo falla

Cortar tracción y conservar el error, revisión, perfil, último enlace y salidas observadas. Si se interrumpió la instalación, cotejar **todos** los módulos con una revisión conocida. `--restore` solo repone `main.py`. Un cambio de manifiesto puede dejar dependencias de distintas versiones. Recuperar el conjunto compatible y verificar hashes con la potencia quitada. Mantener archivos ajenos al manifiesto. Restaurar únicamente los servicios que se habían detenido y estaban activos. Confirmar por separado firmware leído, USB, telemetría y estado físico. Dejar anotado qué perfil quedó instalado y qué queda pendiente.

<a id="calibracion"></a>
## 6. Calibración individual · que los cuatro TT giren a velocidades parecidas

El primer objetivo es que, al pedir una recta, las cuatro ruedas alcancen velocidades periféricas parecidas y arranquen sin tirones. Con estas ruedas del mismo tamaño se pueden comparar inicialmente las vueltas. Si sus diámetros efectivos difieren, comparar distancia por segundo. En una curva, conservar las diferencias que pide el GameSir.

Con los TT sin encoders se puede preparar una **tabla de compensación** en condiciones conocidas. La WH aplicará un porcentaje diferente a cada motor para una misma consigna. La corrección es en lazo abierto. No percibe por sí sola el cambio de suelo, un eje atascado o el agotamiento de la batería. Por eso se separan el ajuste de cada rueda elevada y la comprobación del conjunto en el suelo.

### 6.1 Medir antes de corregir

1. **Fijar las condiciones.** Registrar motor, posición, rueda, sentido, frecuencia, tensión en los drivers y estado de carga. Empezar sin correcciones y con un límite reducido común. Repetir una medición de referencia al final para descubrir si el cambio de batería o temperatura falseó la comparación. Alternar el orden de las ruedas entre series.
2. **Marcar.** Una marca de alto contraste en cada llanta y una referencia fija en el soporte bastan para contar vueltas. La raya compartida por goma y llanta revela deslizamiento relativo. Si la rueda baila, verificar el eje y el encaje antes de atribuirlo a velocidad.
3. **Umbral de arranque.** Desde reposo real, identificar con pulsos cortos el menor porcentaje que inicia el giro de forma repetible. Confirmar con varias salidas desde cero. Anotar por separado avance y retroceso. Un arranque aislado de tres intentos es un dato de irregularidad.
4. **Umbral de mantenimiento.** Una vez girando libremente, bajar la orden poco a poco hasta localizar dónde pierde continuidad. Interrumpir al detenerse. Una rueda puede seguir girando a un valor con el que nunca arrancaría sola. Guardar ambos umbrales.
5. **Curva de respuesta.** Elegir al menos tres niveles comunes dentro del intervalo ya probado, por encima de los umbrales y debajo del techo de ensayo. Registrar el PWM que realmente se aplicó, tras rampa y límites. No usar la posición del stick como medida. Dejar estabilizar antes de contar. Tomar tres repeticiones por nivel y sentido, con pausas y vigilancia de temperatura. Para empezar basta un punto medio en avance, después completar el resto.
6. **Medir sin hardware extra.** Grabar con el móvil las ruedas elevadas desde un ángulo fijo. Con reproducción lenta, contar pasos por la marca en una ventana conocida. Mejor medir entre el primer paso y el último. Si se observan 11 pasos por la marca, entre ellos hay 10 vueltas completas. Usar tiempo real de captura, no la duración ralentizada de reproducción. Tomar la mediana de las repeticiones y conservar mínimo y máximo.

```text
rpm = 60 × vueltas completas / segundos reales
rpm = 60 × vueltas completas × fps de captura / fotogramas transcurridos
velocidad lineal estimada = rpm × circunferencia efectiva / 60
```

Contar 10 vueltas en 8 segundos equivale a 75 rpm. Para medir circunferencia efectiva, marcar en el suelo el recorrido de varias vueltas rodando sin patinar y dividir distancia por vueltas. Si se cuenta a ojo con una ventana corta, una vuelta de error puede superar la diferencia que se intenta corregir. Alargar la observación solo con giro estable. Si dos motores difieren menos que la variación entre repeticiones, mejorar la medición antes de afinar coeficientes.

### 6.2 Primer ajuste barato · un punto de funcionamiento

**Ejemplo inventado para aprender el cálculo.** Los cuatro reciben 40 % real, estabilizados, en avance y en el aire. La rueda más lenta registra 60 rpm. Para igualar alrededor de ese punto se puede empezar reduciendo el resto.

| Rueda | rpm observadas en el ejemplo | Ganancia inicial 60/rpm | PWM estimado para repetir |
| --- | ---: | ---: | ---: |
| FL | 60 | 1,000 | 40 % |
| FR | 75 | 0,800 | 32 % |
| RL | 64 | 0,938 | 38 % |
| RR | 80 | 0,750 | 30 % |

Aplicar una corrección de prueba y volver a medir. La relación entre PWM y rpm puede ser poco lineal, especialmente cerca del arranque. Si la rueda rápida se para al bajarle el porcentaje, esa velocidad no pertenece al intervalo común de funcionamiento fiable. Revisar el umbral o elegir otro objetivo común y volver a medir. Nunca dividir entre cero, aplicar la tabla a un motor parado por roce ni subir todos los demás para compensar una unidad averiada.

**Cuándo basta.** Si a la velocidad de la primera prueba Lux sale con suavidad, mantiene una trayectoria aceptable para el usuario y se para de forma predecible, guardar esa configuración como referencia. Las curvas completas pueden esperar a que aparezca una diferencia al variar la velocidad.

### 6.3 Ajuste por tramos · tres o más puntos por sentido

Para cada motor y sentido, ordenar los pares medidos `(PWM, rpm)`. Revisar saltos o valores decrecientes. Repetir los dudosos en las mismas condiciones. Construir después una tabla inversa `(rpm, PWM)` en la zona estable.

1. Calcular el intervalo común. El extremo inferior es la mayor velocidad mínima estable de los cuatro motores y el superior la menor velocidad máxima comprobada con el límite elegido. Hacerlo por sentido. Si no se solapan, revisar fricción, límites o carga antes de interpolar.
2. Usar una única curva de **consigna a velocidad objetivo** para las cuatro ruedas, con cero exacto y techo común. Definir explícitamente qué ocurre por debajo de la mínima estable. Es preferible una zona de parada conocida a un salto imprevisible. Ensayar una transición progresiva, especialmente al entrar en curva.
3. Para cada rueda, buscar los dos puntos que encierran la velocidad objetivo. Interpolar el PWM entre ellos. Para un objetivo de 65 rpm, si esa rueda da 50 rpm al 30 % y 80 rpm al 45 %, probar 37,5 %. Usar la misma regla de redondeo en código y telemetría.
4. Mantener el signo mecánico pedido, aplicar límites y comprobar el cambio de sentido antes de traducir a polaridad eléctrica. Para pivotes que combinen avance y retroceso, respetar el rango utilizable en ambos sentidos. Si hay que limitar una combinación, reducir los objetivos proporcionalmente para conservar el giro en lo posible.
5. Volver a medir con los cuatro canales activos. La caída de tensión compartida puede alterar la curva conseguida con un único motor. Comparar después en el suelo con la carga prevista.

```text
pwm = pwm1 + (rpm_objetivo − rpm1) × (pwm2 − pwm1) / (rpm2 − rpm1)
dispersión relativa (%) = 100 × (rpm_máxima − rpm_mínima) / mediana_rpm
```

Solo interpolar entre puntos crecientes distintos. No extrapolar por encima del último punto. Usar la dispersión con consignas iguales, ruedas estables y mediana positiva. Para la serie de ejemplo inicial, la mediana es 69,5 rpm y la dispersión es aproximadamente 28,8 %. Registrar el antes y después real, incluida la variación entre repeticiones. No prometer una tolerancia universal para los TT.

### 6.4 Arranque, aceleración y persistencia

- Si el mínimo para arrancar supera el de mantenimiento, estudiar primero una subida limitada hasta el valor de arranque medido. Solo si hace falta, probar una ayuda breve y acotada al salir de reposo. No reactivarla en cada vuelta ni con el stick centrado. Cancelar inmediatamente por B, pérdida, fallo o cero. Sin sensores, el programa no sabe si el pulso consiguió arrancar.
- Vigilar especialmente las órdenes pequeñas al pasar de pivote a curva. Aplicar un mínimo fijo a todas las órdenes positivas y negativas podría convertir un 1 % residual en una sacudida. Ensayar histéresis en el umbral y comprobar que la rueda interior llega a cero.
- Ajustar una cosa por serie. Primero polaridad y montaje, después umbrales, después velocidad estable, después aceleración e inversión, finalmente corrección de trayectoria. Separar parámetros de avance y retroceso si los datos lo justifican.
- Conservar en la configuración versionada la pieza, posición, inversión, condiciones de referencia, curvas, límites y fecha. Cargar una sola vez al inicio, validar números y rangos, identificar la revisión en la captura y evitar escribir flash continuamente. Una pieza sustituida, un cambio de rueda, frecuencia o alimentación requiere revisar la calibración afectada.

<a id="suelo"></a>
## 7. Primera marcha en suelo y diagnóstico

### Fase 5 · medir la trayectoria con carga

Elegir una zona despejada, lejos de bordes y escaleras. Empezar con recorridos cortos, velocidad limitada, parada verificada y acceso al corte. Aumentar la distancia solo si se controla el vehículo. Cambiar una variable por vez y repetir la referencia después de cada ajuste.

1. Marcar una línea recta, una posición inicial y dos referencias centrales en el chasis, delante y detrás. Registrar superficie, peso instalado, reparto de carga, tensión y límite. Probar primero arranque y parada. Comprobar de nuevo la fijación de las ruedas y el apriete.
2. En la prueba de recta usar el mismo mando de avance sin giro y registrar `requested`. Si sus valores difieren a izquierda y derecha, investigar entrada y mezcla antes de corregir motores. Comprobar que la protección de inversión haya terminado. `applied` sí puede diferir si hay calibración.
3. Medir distancia longitudinal y desviación lateral del centro al llegar a la referencia, junto con la orientación final. Acordar un signo, por ejemplo derecha positiva desde la perspectiva del robot. Repetir al menos tres veces a igual velocidad y luego con Lux orientado 180° en el mismo tramo, avanzando de nuevo. Separar esas pruebas de la marcha atrás.
4. Si el desvío cambia con el sentido de la habitación, comprobar pendiente o superficie. Si sigue el mismo lado de Lux, revisar apoyo, ejes, goma, diámetro y calibración. Si aparece sobre todo al arrancar, comparar tiempos de inicio. Si crece durante la marcha estable, comparar velocidades sostenidas. Si aparece al frenar, registrar el punto de corte y la inercia de cada lado.
5. Con deriva repetible en avance hacia la derecha y el lado izquierdo efectivamente más rápido, reducir ligeramente el izquierdo y repetir. Para el caso opuesto, invertir el ajuste. Empezar con un cambio pequeño, por ejemplo un punto porcentual, y guardar el resultado anterior. Corregir en la capa de ajuste, manteniendo intacta la mezcla del GameSir. Probar la marcha atrás por separado.
6. Repetir curvas suaves a ambos lados, luego curvas cerradas y finalmente un pivote breve si hay margen. En una base de cuatro ruedas fijas girar exige deslizamiento lateral. Si el giro cerrado exige demasiado esfuerzo, probar un radio mayor, mantener algo de movimiento en el lado interior y revisar adherencia y distancia entre ejes antes de subir potencia.

```text
desviación en cm/m = desviación lateral firmada en cm / avance longitudinal en m
+6 cm en 1,5 m → +4 cm/m hacia la derecha
```

Comparar la mediana y la peor pasada con y sin corrección. La desviación lateral final no equivale por sí sola al ángulo del chasis. Una trayectoria en S puede acabar cerca de la línea. El criterio de aceptación se fija con el usuario según el espacio y la velocidad, conservando medidas de parada y repetibilidad.

### Si algo falla

| Observación | Comprobación que discrimina causas |
| --- | --- |
| El coche virtual responde y los cuatro TT permanecen quietos | Revisar perfil, permiso, `applied`, potencia en ambos drivers y masa común. Distinguir la WH real de una muestra antigua o del banco. |
| Se mueve otra rueda | Probar un único índice. Seguir desde GPIO hasta entrada, placa y borna. Buscar sobre todo el cruce FR/RL entre orden de arrays y orden por driver. |
| Una rueda gira siempre al revés | Verificar A/B y polaridad de ese canal. Corregir una sola vez. Evitar cambiar signos globales o la mezcla por una pieza. |
| Un motor tarda en arrancar | Comparar su mínimo de arranque con el de marcha, tensión durante el arranque y rozamiento. Si se mueve al elevarlo, revisar carga y alineación. |
| Se desvía aunque los cuatro porcentajes sean iguales | Contar vueltas, revisar apoyo y las marcas goma–llanta. Comparar lados a la misma tensión. Una orden igual no mide velocidad. |
| Una rueda sigue fallando tras corregir | Con potencia quitada intercambiar de forma documentada dos conexiones de motor, una variable cada vez. Probar solo en el aire con pulsos limitados. Si el fallo sigue al canal, revisar señal, cableado y driver. Si sigue al conjunto, aislar rueda, motor y soporte. Restaurar el mapa y comprobar sentidos. |
| La WH se reinicia o cae BLE al arrancar cuatro | Comparar uno y cuatro, observar tensión de tracción y lógica, retornos y conexiones. Separar una caída de alimentación de un error del programa antes de tocar los tiempos BLE. |
| Se para manteniendo el stick o sigue tras perder radio | Registrar `age`, `link_id`, fase, plazo de mando y tiempos del bucle. Comprobar la política de vigencia de HID y el momento real del evento. |
| La animación parece recta con una trasera lenta | Examinar los cuatro números y el giro físico. La trayectoria gráfica original usa solo las delanteras. |
| Calor, olor, atasco, ruido nuevo o tablero que flexa | Cortar potencia. Revisar rozamiento, eje, tornillería, tensión y corriente antes de repetir. No compensarlo con más PWM. |

<a id="registro"></a>
## 8. Evolución y registro para la siguiente sesión

### Qué sensores permitirían mejorar después

- **IMU del chasis.** El giroscopio permite observar el giro del cuerpo. Para una recta, estimar primero el sesgo en reposo y comprobar ejes y signo con un giro conocido. Con el mando pidiendo recta, ensayar una corrección diferencial pequeña y limitada. Reiniciar la referencia al parar o al pedir giro, dejar de corregir con lectura vencida y medir vibraciones. La [prueba de IMU](../experiments/imu-mpu6050.md) no acredita la precisión sobre el vehículo. El giroscopio por sí solo no identifica qué rueda va lenta.
- **Encoders por motor.** Medir pulsos por vuelta real de salida y fijar si se cuentan uno, dos o cuatro flancos por ciclo. Con `N` cuentas firmadas en una ventana de `dt` segundos, `rpm = 60 × N / (cuentas_por_vuelta × dt)`. Validar sentido, niveles, pines libres y frecuencia de conteo antes de elegir hardware. Una tabla de compensación sirve de punto de partida para un regulador PI por rueda, con integral limitada y reinicio al parar. La estimación de recorrido seguirá siendo sensible al patinaje.
- **Combinación posterior.** La mezcla produce objetivos por rueda, los encoders corrigen velocidades individuales y la IMU contrasta el giro del cuerpo. Las correcciones quedan sujetas a la misma parada y límites. No sustituir automáticamente la pérdida del mando por una maniobra autónoma durante esta etapa.

### Plantilla de trabajo

Copiar las tablas necesarias a la ficha del ensayo en [experimentos](../experiments/README.md) cuando se realice. En esta guía conservar el punto de reanudación, referencias a las medidas aceptadas y cambios en el procedimiento. Evitar duplicar cada pasada. Dejar «sin medir» donde falten datos. Un cero en una medición es un resultado.

```text
Fecha y responsable de la observación
Revisión en Windows / copia en Pi / manifiesto y hashes verificados en WH
Placa identificada, versión MicroPython, propietario del USB y perfil al entrar
Drivers y revisión, batería, tensión máxima y en vacío, caída bajo carga
Chasis, ruedas, carga instalada, superficie, frecuencia PWM y techo del ensayo
Permiso de marcha, criterio de parada acordado y forma de corte
Prueba realizada, resultado, incidencia y evidencia
Perfil y servicios al salir, potencia conectada o retirada
Confirmación del usuario, fase alcanzada, siguiente paso y cuestiones abiertas
```

| Posición | ID de pieza | Sentido positivo verificado | Invertir | Rueda y juego | Anclaje |
| --- | --- | --- | --- | --- | --- |
| FL | — | — | — | — | — |
| FR | — | — | — | — | — |
| RL | — | — | — | — | — |
| RR | — | — | — | — | — |

| Pieza y sentido | V bajo carga | Arranque % | Mantiene % | PWM aplicado % | Vueltas y segundos observados | rpm 1 / 2 / 3 | Mediana | Ajuste y repetición |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — | — | — |

| Fallo o maniobra | Velocidad inicial | Evento → PWM cero | PWM cero → parada física | Recorrido residual | Rearme | Peor caso |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — |

| Serie y cambio único | Sentido y suelo | Consigna | Distancia | Desvío cm/m | Orientación final | Resultado repetido |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — |

### Lista de avance

- [x] GameSir conectado por BLE en pruebas previas. Mezcla, salida virtual y reconexión con centrado comprobadas.
- [x] Mapa de GPIO aprobado y revisión de la lógica en Windows. Cuatro TT y ruedas montados según el usuario.
- [x] Prototipo de un MDD3A. PWM en RAM y maniobras en suelo con GameSir.
- [ ] Resolver diagonales y validar con el usuario. Integración persistente y telemetría pendientes.

Las fases siguientes corresponden al montaje de cuatro canales. La prueba agrupada anterior no las da por completadas.
- [ ] Fase 0. Confirmar material y suministro, comprobar geometría y preparar corte.
- [ ] Fase 1. Implementar los módulos de potencia y validar el cálculo con salidas simuladas.
- [ ] Fase 2. Identificar WH, respaldar, instalar y comprobar reposo sin potencia de motor.
- [ ] Fase 3. Verificar los cuatro canales individualmente y registrar polaridad.
- [ ] Fase 4. Validar maniobras, límites, pérdida, rearme, bloqueos y parada con ruedas elevadas.
- [ ] Registrar ajuste inicial por rueda y repetir con los cuatro canales activos.
- [ ] Fase 5. Medir rectas, curvas y parada en suelo. Guardar la revisión de referencia aceptada por el usuario.

**Mensaje que se puede usar al reanudar**

> Lee AGENTS.md y docs/hardware/drivetrain.md. Comprueba qué fase y qué material están confirmados. Retoma desde el primer punto pendiente, conserva el GameSir y la telemetría y coordina conmigo antes de mover ningún motor.

### 16 de diciembre de 2026 · preparación en suelo

Windows, Pico WH identificada por USB y RP2040 confirmado en REPL. Se compararon las cuatro fuentes residentes. Solo wheel_output.py difería del PC. Se cargaron en RAM la versión local de ese módulo y [floor_probe.py](../../deploy/pico/floor_probe.py) con allow_pulse=False. La placa publicó cuatro consignas PWM nulas durante búsqueda BLE. Son valores leídos por software, sin medición eléctrica ni validación de giro.

El ensayo se pierde al reiniciar. No pertenece al manifiesto de arranque. Tras neutro, A más stick izquierdo recto hacia delante supera el umbral del ensayo. El modo seco consume el intento con consignas nulas. No habilitar potencia sin coordinarlo con José Antonio. Los límites propuestos de 30 % y 180 ms son provisionales. Falta validar el enlace, el corte y el sentido físico.

### 16 de diciembre · mando en suelo RC50H

Tras el ensayo de impulso se pasó a control temporal con A mantenido. El usuario confirmó giro correcto y avance invertido en el primer montaje. La fuente [floor_control.py](../../deploy/pico/floor_control.py) invierte traslación conservando giro, limita al 50 % y elimina la caducidad de 1,5 s por petición expresa. Un informe sin cambios sigue vigente hasta nuevo informe o desconexión detectada. El temporizador de bloqueo del bucle es independiente.

RC50H usa StickMixer de drive.py. Bloqueo horizontal a 15° hasta salir de 19°, vertical a 10° hasta salir de 14°, transición gradual hacia las diagonales. Siete pruebas de cálculo en Windows. Carga solo en RAM sobre WH identificada, concatenando drive.py, wheel_output.py y floor_control.py sin reimportar drive desde flash. No sustituye main.py ni activa este filtro en el simulador residente.

El usuario informó de una mejora clara al desviarse ligeramente del eje y de atascos al llevar el stick a las diagonales. Desconectó la Pico y dejó en pausa el ensayo. Se [compararon las consignas en Windows](../experiments/stick-sectors.md) sin tocar la WH. No asumir que RC50H sigue en RAM tras perder alimentación. La prioridad indicada es depurar el stick antes del trabajo de red.

**Qué se consiguió.** Desde los botones TEST del Cytron se pasó al control por GameSir directo a la WH, con la KAVAN para los motores y el USB del PC para la WH. El impulso corto produjo sonido sin desplazamiento claramente observado. Con el ensayo de 1,5 s el usuario sí observó desplazamiento y distinguió el sentido invertido. Después se pasó a conducción sostenida. Queda por confirmar explícitamente cada sentido tras la corrección. La Pi 5 y el panel quedaron fuera de ese recorrido de control.

**Cómo funcionaba el último ensayo.** [RC50H](../../deploy/pico/floor_control.py) requiere enlace, neutro sin botones y A mantenido para conducir. B desarma. Usa PWM a 16 kHz, intervalos nominales de 40 ms, rampa independiente y espera de 80 ms en inversión. El temporizador de 150 ms protege ante bloqueo del bucle. Esos plazos son del código. No se midió la distancia de frenado ni la latencia física ante desconexión. La salida de diagnóstico RC50H no es la trama LUXRC1 del panel.

**Incidencias separadas.** En el [estudio de diagonales](../experiments/stick-sectors.md) se reprodujo la caída de consigna por software con entradas sintéticas. A 45° y recorrido circular completo se pidieron +34 y +10. A 60° se pidieron +18 y 0. La [goma de una rueda](chassis.md) patinó de forma esporádica según el usuario. No atribuirle el defecto del stick. Tampoco se verificó la hipótesis de batería baja.

**Continuidad.** El usuario cuestionó el uso repetido de RAM para el software habitual de la WH. Quiere actualizar los archivos del robot desde la fuente de Windows y poder arrancar sin el PC. Aún falta integrar el control en el arranque, conservar la configuración privada, comprobar las versiones tras reinicio y validar la correspondencia con el panel. El banco de experimentos sigue siendo la Pico 2 W.
