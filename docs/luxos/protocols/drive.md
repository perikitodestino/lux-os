# GameSir → WH → lux-drive → panel

**Alcance.** BLE HID, telemetría LUXRC1, mezcla y salidas simuladas.
**Estado.** LUXRC1 corresponde al programa residente de telemetría. El [ensayo físico RC50H](../../hardware/drivetrain.md#registro) usó otro bucle temporal en RAM y su propia salida de diagnóstico.

Para pasar de las órdenes simuladas a los MDD3A, consultar la [guía de tracción](../../hardware/drivetrain.md). Los campos propuestos allí aún no forman parte del protocolo activo.

La Pico WH recibe el GameSir G7 Pro 8K en modo Android por BLE. [gamepad.py](../../../luxos/pico/gamepad.py) gestiona el enlace. [main.py](../../../luxos/pico/main.py) emite aproximadamente cada 40 ms una línea con el prefijo `LUXRC1 ` y un objeto JSON.

| Campo | Interpretación |
| --- | --- |
| link, error, report, age | Fase, error, informe HID hexadecimal y edad en ms. Un mando quieto puede conservar el último informe. |
| buttons, armed, mode | Botones, permiso tras volver a neutro y maniobra. `await-neutral` espera el centrado del stick izquierdo. |
| requested | Mezcla de [drive.py](../../../luxos/pico/drive.py), escala de −100 a 100. El giro combina pivote y curva hasta un 40 % de avance normalizado. |
| wheels | Resultado de [wheel_output.py](../../../luxos/pico/wheel_output.py) tras proteger inversiones. Orden delantera izquierda, delantera derecha, trasera izquierda, trasera derecha. |

Un objetivo cero para inmediatamente la consigna. Al invertir signo se reduce la salida hacia cero, se esperan al menos 80 ms en cero y se recupera progresivamente con paso de 400 puntos/s. Es una rampa de inversión, no un límite general de aceleración ni una garantía eléctrica. B solicita freno. Véanse [pruebas](../../experiments/gamesir-ble-input.md) y [GPIO aprobados](../../hardware/gpio.md).

El [lector Linux](../../../luxos/pi5/modules/movement/read_drive.py) comprueba cuatro enteros en rango y añade `timestamp` en ms. Publica `$XDG_RUNTIME_DIR/lux-drive/latest.json`. La [API](../../../luxos/web/src/pages/api/drive.ts) descarta muestras de 750 ms o más. El panel dibuja órdenes calculadas, no velocidades medidas. La caducidad de la vista no actúa como freno físico.
