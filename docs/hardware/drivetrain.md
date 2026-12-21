# Tracción de Lux · del GameSir a los cuatro motores TT

**Alcance.** Firmware de la Pico 2 W (RP2350), mando, salidas, panel y pruebas de la plataforma con un Cytron MDD3A.
**Estado.** José Antonio confirmó la marcha en suelo el 19/12/2026. Dos TT sin encoder por lado, dos canales en total, control persistente.
**Punto de reanudación.** Medir parada ante pérdida del mando y comprobar el rearme con tracción. Queda por probar el USB de datos de la Pico 2 W en Linux. [Con dos drivers](four-channel-drive.md) cambia el cableado y hará falta otro control de salidas.

## Retomar con un solo Cytron

1. Consultar [AGENTS.md](../../AGENTS.md), confirmar el montaje con el usuario y seguir la [identificación](../installation/pico.md#antes-de-intervenir). Solo **Pico 2 W con RP2350** para la plataforma. La Pico WH RP2040 queda en el banco y puede conservar firmware anterior. Si la identidad es dudosa, parar y preguntar antes de abrir un puerto o interrumpir servicios.
2. Para revisar el software basta el PC. [El instalador](../../deploy/pico/deploy_pico.py) declara seis archivos en este orden: `drive.py`, `gamepad.py`, `wheel_output.py`, `transfer.py`, `boot.py` y `main.py`. Un control de hashes por USB interrumpe el bucle y reinicia al salir. Coordinar el mantenimiento con tracción desconectada. Conservar emparejamiento y credenciales ajenas al manifiesto.
3. Para observar, usar la [telemetría del panel](#telemetria) si la Pi está conectada. El GameSir controla directamente la Pico por BLE. La Pi y el navegador pueden ausentarse. Una comprobación de documentación o del panel no requiere cargar firmware.
4. Si el usuario pide una prueba física, [acordar la serie](#siguiente-ensayo). Esperar su señal antes de mover motores. El último resultado confirmado está en el [registro de la Pico 2 W](#rp2350).

<a id="montaje"></a>
## Montaje vigente

El MDD3A instalado agrupa las ruedas izquierdas en M1 y las derechas en M2. La KAVAN alimenta la tracción. La controladora tiene alimentación independiente. El [mapa de GPIO](gpio.md) distingue este cableado de la distribución futura. M1A, M1B, M2A y M2B son las entradas de control en GP10, GP11, GP12 y GP13, respectivamente. GND de control en el pin físico 18. Con alimentación USB, 5V0 queda libre.

El [montaje en madera](chassis.md) es provisional. Se observaron holgura en los ejes, dificultad para trasladar los agujeros de los soportes y deslizamiento ocasional de la goma sobre la llanta. Para medir deriva, marcar llanta y goma y distinguir movimiento del eje, de la llanta y de la banda de rodadura. Cada lado comparte señal. Un ajuste individual por rueda requiere canales independientes.

<a id="recorrido"></a>
## Recorrido de una orden

```text
GameSir G7 Pro 8K · modo Android, Bluetooth LE
    → gamepad.py     recibe un informe HID y mantiene el estado del enlace
    → main.py → SectorDrive → límite radial → SharedRamp
    → corrección de sentido → paired_pwm → MDD3A → cuatro TT

Lectura paralela de la Pico → LUXRC1 por USB o muestra autenticada Wi-Fi → lux-drive → panel
```

**Telemetría** es lo que la Pico cuenta sobre lo que está haciendo. **Consigna** es el valor que quiere alcanzar el programa. **PWM** son pulsos eléctricos cuyo tiempo activo se puede regular. Con los TT actuales, la Pico 2 W conoce los pulsos que ordena y carece de una medida del giro real. Una rueda bloqueada puede aparecer animada en pantalla. El robot también podría moverse mientras el panel muestra «sin señal».

### Código vigente de la Pico

| Fuente | Conducta comprobable |
| --- | --- |
| [gamepad.py](../../luxos/pico/gamepad.py) | Busca el nombre del GameSir, descubre HID y se suscribe a notificaciones. Acepta informes de 10 bytes de la conexión y características conocidas. Guarda `report`, `report_at`, `phase`, `link_id` y errores. Al reiniciar la búsqueda vacía el informe. |
| [main.py](../../luxos/pico/main.py) | Publica y aplica PWM cada 40 ms nominales. Exige neutro sin botones tras cambiar de enlace, frenar con B o perder el permiso. Mantener A habilita la marcha. El temporizador de 150 ms pone las salidas a cero si el bucle se bloquea. |
| [drive.py](../../luxos/pico/drive.py) | SectorDrive usa X e Y del stick izquierdo, centro 128, zona de reposo inclusiva de 118 a 138. El radio regula intensidad. Cambia de recta a giro cerca de 52° y vuelve a recta cerca de 38°. El empate al salir del centro da giro. |
| [wheel_output.py](../../luxos/pico/wheel_output.py) | SharedRamp mantiene ambos lados sincronizados y paired_pwm genera las cuatro entradas del Cytron. La transformación (−R, −L) corrige la traslación del montaje actual. |
| [boot.py](../../luxos/pico/boot.py) | Inicia Wi-Fi con el fichero privado guardado, sin esperar a que el router asigne dirección. |
| [transfer.py](../../luxos/pico/transfer.py) | Gestiona el enlace de mantenimiento, la muestra de telemetría y el límite de potencia. El valor de arranque es 50 %. El panel admite 0–100 % y avisa por encima del 75 %. |

### Qué orden sale en cada maniobra

En marcha estable con permiso, el ángulo del stick elige una de cuatro maniobras y el radio regula la intensidad. `SectorDrive` es el camino activo. `StickMixer` y la mezcla gradual corresponden a ensayos previos. El bucle configura PWM a 16 kHz. La tabla incluye la corrección de polaridad del montaje actual.

| Stick izquierdo | Signos lógicos izquierda / derecha | GPIO con PWM al estabilizar |
| --- | --- | --- |
| Arriba | + / + | GP11 y GP12 |
| Abajo | − / − | GP10 y GP13 |
| Derecha | + / − | GP10 y GP12 |
| Izquierda | − / + | GP11 y GP13 |
| Neutro o sin permiso | 0 / 0 | Ninguno |

**Inversión real del cálculo.** Si una rueda está a +100 y se pide −100, con ciclos exactos de 40 ms se obtiene esta secuencia. El primer valor es el estado de partida.

```text
+100 → +84 → +68 → +52 → +36 → +20 → +4 → 0 → 0 → −16 → −32 → −48 → −64 → −80 → −96 → −100
```

Hasta 16 puntos por ciclo, 400 puntos/s. El primer cero llega a los 280 ms y el primer valor negativo a los 360 ms. `SharedRamp` usa pasos fijos de 40 ms por actualización. Con retrasos el proceso puede durar más. Si llega una petición de cero, el valor se hace cero en la siguiente actualización, incluso durante la rampa. La espera protege la inversión y no demuestra que la rueda haya dejado de girar.

El [ensayo GameSir](../experiments/gamesir-ble-input.md) incluye pérdida de conexión y confirmación del usuario al reconectar con el stick desplazado. La barrera de centrado se vio en el coche virtual. Falta cronometrar el corte real desde la pérdida de radio hasta la detención mecánica.

### Permiso, corte y límites

- Una conexión nueva exige recibir neutro sin botones. Después, mantener A habilita la marcha. Soltar A corta la salida. Si el stick sigue desplazado hace falta volver al centro sin pulsar antes de rearmar. B desarma incluso con A pulsado.
- Un cambio de enlace, informe ausente, límite cero, sesión de carga, vencimiento del temporizador o ciclo de más de 150 ms desarman. El bloque `finally` apaga las salidas al salir del programa. La protección temporal del bucle de control y la detección de pérdida de radio son mecanismos distintos.
- Mientras el mando permanezca conectado puede conservarse el último informe. `age` creciente por sí solo no distingue un stick inmóvil de una entrada congelada. Medir la parada desde la pérdida de radio, la llegada a PWM cero y la inmovilidad de la rueda por separado.
- La Pico puede seguir encendida al quitar la batería del driver. Verificar reposo y desarme antes de restituir potencia. El valor del límite no acredita tensión, velocidad, consumo ni distancia de frenado. [Alimentación](power.md).

<a id="telemetria"></a>
## Leer la telemetría sin ocupar el puerto

[El lector Linux](../../luxos/pi5/modules/movement/read_drive.py) prioriza el USB emparejado y en su ausencia consulta muestras autenticadas por Wi-Fi. Comprueba cuatro enteros en `wheels`, añade `timestamp` y `transport` y publica la muestra por sustitución de archivo. El [contrato LUXRC1](../luxos/protocols/drive.md) explica `requested`, `wheels` y `pwm`. En una sesión SSH del usuario de servicio, con el lector ya instalado, se puede consultar el estado sin abrir una segunda sesión serie.

```sh
systemctl --user is-active lux-drive
cat "$XDG_RUNTIME_DIR/lux-drive/latest.json"
journalctl --user -u lux-drive -n 25 --no-pager
```

En el navegador del panel, consultar `/api/drive` del mismo origen. Revisar la actualidad de `timestamp` y la fase de enlace. El archivo puede faltar si el lector no tiene la Pico 2 W. Un panel sin datos no concede permiso para asumir que las salidas están a cero.

La [API de Astro](../../luxos/web/src/pages/api/drive.ts) descarta muestras con antigüedad de 750 ms o más. El [panel React](../../luxos/web/src/components/DrivePanel.tsx) espera 55 ms entre consultas con telemetría y 800 ms sin ella. Cancela a los 650 ms y pausa las consultas en segundo plano. Por diseño se pueden perder estados breves en la vista. `timestamp` mide recepción en Linux, `age` mide antigüedad del HID en la Pico 2 W. La interfaz puede actualizarse mientras `age` crece.

**Límite del simulador actual.** Las cuatro animaciones individuales usan `wheels`, pero la posición y el ángulo salen de los dos primeros valores. El botón «Centrar coche» modifica la representación gráfica. Al independizar motores, etiquetar la trayectoria como estimada. Para visualizar consignas por lado se pueden promediar FL con RL y FR con RR. No usar el promedio de PWM calibrados para inferir deriva. Una rueda rápida puede necesitar menos PWM precisamente para ir recta.

## Siguiente ensayo

Primero con las ruedas libres y un corte físico accesible, acordar con José Antonio límite, zona despejada, duración y señal de parada. Con A y B sueltos comprobar neutro, aplicar una orden baja, soltar A y verificar cero. Repetir con B. En una serie aparte interrumpir BLE con el stick desplazado y reconectar sin centrar. Comprobar que no arranca antes de centrar sin botones y volver a habilitar. Registrar en el mismo vídeo el mando y las ruedas si se van a medir tiempos. Un indicador en la web puede perder transitorios.

Registrar batería, superficie, sentido, límite, demora al corte, distancia y peor caso. Si hay movimiento inesperado, cortar tracción y conservar evidencia. Una prueba por Wi-Fi no valida el USB físico en Linux. Si cambia un controlador, usar la [guía de recuperación del firmware](../installation/pico.md#actualizar-solo-cuando-proceda).

## Ampliación opcional

El [plan de cuatro canales](four-channel-drive.md) conserva el mapa de dos MDD3A, propuestas de firmware, calibración, alineación y encoders. El [segundo driver](../project/decisions/002-dual-cytron.md) ya está en casa y se queda en su caja. Los perfiles de prueba individual, `applied` y `rpm` son propuestas. No están en el firmware instalado.

<a id="registro"></a>
## Registro por placa

<a id="rp2350"></a>
### 19 de diciembre · Pico 2 W en plataforma

MicroPython 1.29.0, firmware persistente y un Cytron con GP10–13. El primer enlace agotó la espera. Después del emparejamiento se observaron 100 s de enlace continuo por USB y 80 consultas correctas por Wi-Fi. El panel de la Pi 5 recibió avance (GP11 y GP12), derecha (GP10 y GP12), retroceso (GP10 y GP13) y PWM cero al soltar A. Sin batería de tracción. Reinicio remoto con recuperación de Wi-Fi, informe HID centrado y límite del 50 %. Después, José Antonio confirmó la marcha física con la Pico 2 W. La velocidad queda sin medir. Pendiente comprobar la conexión USB directa a la Pi 5.

### Histórico de la WH · RP2040

Los ensayos del 16 y el 17 corresponden a la WH anterior al cambio de roles. Las observaciones y tareas abiertas de esas fechas explican la evolución. Para el trabajo actual volver a [la ruta de la Pico 2 W](#retomar-con-un-solo-cytron).

#### 16 de diciembre de 2026 · preparación en suelo

Windows, Pico WH identificada por USB y RP2040 confirmado en REPL. Se compararon las cuatro fuentes residentes. Solo wheel_output.py difería del PC. Se cargaron en RAM la versión local de ese módulo y [floor_probe.py](../../archive/experiments/rp2040-drive/floor_probe.py) con allow_pulse=False. La placa publicó cuatro consignas PWM nulas durante búsqueda BLE. Son valores leídos por software, sin medición eléctrica ni validación de giro.

El ensayo se pierde al reiniciar. No pertenece al manifiesto de arranque. Tras neutro, A más stick izquierdo recto hacia delante supera el umbral del ensayo. El modo seco consume el intento con consignas nulas. No habilitar potencia sin coordinarlo con José Antonio. Los límites propuestos de 30 % y 180 ms son provisionales. Falta validar el enlace, el corte y el sentido físico.

#### 16 de diciembre · mando en suelo RC50H

Tras el ensayo de impulso se pasó a control temporal con A mantenido. El usuario confirmó giro correcto y avance invertido en el primer montaje. La fuente [floor_control.py](../../archive/experiments/rp2040-drive/floor_control.py) invierte traslación conservando giro, limita al 50 % y elimina la caducidad de 1,5 s por petición expresa. Un informe sin cambios sigue vigente hasta nuevo informe o desconexión detectada. El temporizador de bloqueo del bucle es independiente.

RC50H usa StickMixer de drive.py. Bloqueo horizontal a 15° hasta salir de 19°, vertical a 10° hasta salir de 14°, transición gradual hacia las diagonales. Siete pruebas de cálculo en Windows. Carga solo en RAM sobre WH identificada, concatenando drive.py, wheel_output.py y floor_control.py sin reimportar drive desde flash. No sustituye main.py ni activa este filtro en el simulador residente.

El usuario informó de una mejora clara al desviarse ligeramente del eje y de atascos al llevar el stick a las diagonales. Desconectó la Pico y dejó en pausa el ensayo. Se [compararon las consignas en Windows](../experiments/stick-sectors.md) sin tocar la WH. No asumir que RC50H sigue en RAM tras perder alimentación. La prioridad indicada es depurar el stick antes del trabajo de red.

**Qué se consiguió.** Desde los botones TEST del Cytron se pasó al control por GameSir directo a la WH (RP2040) en ese ensayo, con KAVAN para los motores y USB del PC para la placa. El impulso corto produjo sonido sin desplazamiento claramente observado. Con el ensayo de 1,5 s el usuario sí observó desplazamiento y distinguió el sentido invertido. Después se pasó a conducción sostenida. Queda por confirmar explícitamente cada sentido tras la corrección. La Pi 5 y el panel quedaron fuera de ese recorrido de control.

**Cómo funcionaba el último ensayo.** [RC50H](../../archive/experiments/rp2040-drive/floor_control.py) requiere enlace, neutro sin botones y A mantenido para conducir. B desarma. Usa PWM a 16 kHz, intervalos nominales de 40 ms, rampa independiente y espera de 80 ms en inversión. El temporizador de 150 ms protege ante bloqueo del bucle. Esos plazos son del código. No se midió la distancia de frenado ni la latencia física ante desconexión. La salida de diagnóstico RC50H no es la trama LUXRC1 del panel.

**Incidencias separadas.** En el [estudio de diagonales](../experiments/stick-sectors.md) se reprodujo la caída de consigna por software con entradas sintéticas. A 45° y recorrido circular completo se pidieron +34 y +10. A 60° se pidieron +18 y 0. La [goma de una rueda](chassis.md) patinó de forma esporádica según el usuario. No atribuirle el defecto del stick. Tampoco se verificó la hipótesis de batería baja.

**Continuidad.** El usuario cuestionó el uso repetido de RAM para el software habitual de la WH. Quiere actualizar los archivos del robot desde la fuente de Windows y poder arrancar sin el PC. Aún falta integrar el control en el arranque, conservar la configuración privada, comprobar las versiones tras reinicio y validar la correspondencia con el panel. Estos eran los pendientes de aquel ensayo. Desde el 19/12 la Pico 2 W lleva la tracción persistente y la WH se destina al banco.

#### 17 de diciembre de 2026 · conducción persistente

WH alimentada por POCO F7 OTG, KAVAN desconectada. Instalación desde Windows por Wi-Fi, reinicio y cotejo SHA-256 de los seis módulos. Las 327 680 combinaciones de entrada y estado previo al 50 % coincidieron con el [simulador](../experiments/stick-sectors.md). Se conservó el servidor de mantenimiento en esa instalación.

El primer intento con A y stick desplazado quedó bloqueado hasta centrar y soltar. En la repetición el GameSir produjo avance (+50/+50), derecha (+50/−50) y retroceso (−50/−50). Lectura PWM en orden GP10 a GP13 respectivamente [0,32772,32772,0], [32772,0,32772,0] y [32772,0,0,32772]. Tras soltar A se observaron cuatro ceros. En esa prueba quedó pendiente validar en suelo, incluida la parada por pérdida de enlace.

El panel de la Pi recibió por Wi-Fi la confirmación de los límites 75, 76, 100 y de nuevo 50 %. El aviso apareció a partir de 76. El ajuste dura hasta reiniciar. El usuario decide tras probar si aumenta la histéresis.
