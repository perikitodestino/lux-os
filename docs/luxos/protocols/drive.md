# GameSir → Pico 2 W → lux-drive → panel

**Alcance.** Telemetría LUXRC1, PWM del Cytron y límite de potencia.
**Estado.** Migración a RP2350 verificada el 19 de diciembre de 2026. Firmware persistente. Ver [ensayo y cableado](../../hardware/drivetrain.md#registro).

La Pico 2 W recibe el GameSir G7 Pro 8K en modo Android por BLE. [gamepad.py](../../../luxos/pico/gamepad.py) gestiona el enlace. [main.py](../../../luxos/pico/main.py) emite aproximadamente cada 40 ms una línea con el prefijo `LUXRC1 ` y un objeto JSON.

| Campo | Interpretación |
| --- | --- |
| link, error, report, age | Fase, error, informe HID hexadecimal y edad en ms. Un mando quieto puede conservar el último informe. |
| buttons, armed, enabled, mode | Botones, permiso tras neutro, habilitación con A y maniobra aplicada. B desarma. |
| requested | Objetivo radial en cuatro sectores con el límite aplicado. |
| limit, pwm | Porcentaje máximo y lectura de los cuatro registros PWM en orden GP10 a GP13. |
| wheels | Resultado de [wheel_output.py](../../../luxos/pico/wheel_output.py) tras proteger inversiones. Orden delantera izquierda, delantera derecha, trasera izquierda, trasera derecha. |

Al soltar A o centrar se corta la consigna. Al cambiar de maniobra los lados frenan juntos hasta cero, esperan 80 ms y suben con pasos de hasta 16 puntos cada 40 ms.

El lector prioriza el USB emparejado. En su ausencia utiliza el cliente de [transferencia](../../installation/pico.md) y solicita muestras autenticadas por Wi-Fi. PATCH /api/drive acepta un entero limit entre 0 y 100. El lector transmite el cambio por USB o Wi-Fi y el panel espera confirmación en una muestra nueva. El límite vuelve a 50 al arrancar. La conducción BLE funciona sin el servidor.

El [lector Linux](../../../luxos/pi5/modules/movement/read_drive.py) comprueba cuatro enteros en rango y añade `timestamp` en ms. Publica `$XDG_RUNTIME_DIR/lux-drive/latest.json`. La [API](../../../luxos/web/src/pages/api/drive.ts) descarta muestras de 750 ms o más. El panel dibuja órdenes calculadas, no velocidades medidas. La caducidad de la vista no actúa como freno físico.
