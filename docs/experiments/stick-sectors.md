# Diagonales del GameSir · cuatro maniobras con intensidad proporcional

**Alcance.** Lux, control en suelo RC50H, stick izquierdo y un Cytron con dos TT por lado. Simulación local de consignas y transiciones.
**Estado.** 16 de diciembre de 2026. Hipótesis comparadas en Windows sobre la revisión `148bf6b`. Pruebas físicas en pausa. Sin cambios en LuxOS, en la Pico ni en la Pi.

## Qué se intenta resolver

En el [ensayo de suelo](../hardware/drivetrain.md#registro) el usuario vio que el control cerca de los ejes había mejorado, pero las diagonales a fondo seguían atascándose. Quiere poder elegir avance, retroceso o rotación a izquierda o derecha en todo el recorrido útil, sin dejar un lado débil por el ángulo del pulgar. La propuesta sacrifica las curvas en marcha de este modo de conducción. Sigue siendo posible conservarlas en otro perfil si en el futuro interesan.

Con un único MDD3A las dos ruedas de cada lado comparten señal. Las tablas dan el **objetivo lógico de PWM en porcentaje, izquierda / derecha**, con signo positivo hacia delante. Un valor de 50 significa que se alcanza el tope de este ensayo. No se midieron RPM, intensidad, agarre ni par. Que baje la consigna es verificable. El peso de ese efecto en el atasco real queda por medir.

## Reconstrucción de RC50H

Se importa `StickMixer` de [drive.py](../../luxos/pico/drive.py), con el factor 0,5 de [floor_control.py](../../archive/experiments/rp2040-drive/floor_control.py), suponiendo control habilitado. Se separa la consigna de las rampas y de la corrección de polaridad y orden `(-R, -L)`. El cálculo del residente usa otra ruta. En la tabla cada muestra parte del centro.

El stick simulado describe una circunferencia de radio 127 alrededor de (128, 128). Cada coordenada se redondea a un byte. Los ángulos se miden desde arriba hacia la derecha. Conviene distinguir una diagonal circular de la esquina de un cuadrado. A 45° se obtiene (218, 38). Una entrada (255, 0) en RC50H daría +50 / 0. No se conoce la envolvente exacta del mando en aquella prueba.

| Ángulo a fondo | RC50H | Propuesta si venía avanzando | Propuesta si venía girando a la derecha |
| --- | --- | --- | --- |
| 0° | +50 / +50 | +50 / +50 | +50 / +50 |
| 30° | +42 / +23 | +50 / +50 | +50 / +50 |
| 40° | +37 / +14 | +50 / +50 | +50 / −50 |
| 45° | +34 / +10 | +50 / +50 | +50 / −50 |
| 50° | +30 / +8 | +50 / +50 | +50 / −50 |
| 60° | +18 / 0 | +50 / −50 | +50 / −50 |
| 90° | +50 / −50 | +50 / −50 | +50 / −50 |

El bloqueo actual ayuda junto a cada eje. Fuera de él, al acercarse a una diagonal cae la componente vertical y la mezcla reduce además el lado interior de la curva. En 65 de 360 muestras a fondo, un lado recibió un objetivo de magnitud 10 o inferior, dos de ellas a cero. Se usa 10 para describir la distribución, sin adjudicarle un umbral de arranque a los TT.

## Separar maniobra e intensidad

- **Ampliar otra vez las bandas actuales** conserva curvas, pero desplaza la zona de mezcla. Imponer un mínimo solo al motor interior mantendría la asimetría y exigiría calibrar qué mínimo mueve el conjunto.
- **Cuatro sectores fijos** eliminan la mezcla. En recta ambos lados llevan el mismo signo, en rotación signos opuestos. Una frontera fija a 45° cambia de maniobra con cada cruce, aunque sea diminuto.
- **Cuatro sectores con memoria del gesto** hacen lo mismo y conservan la maniobra en una franja alrededor de cada diagonal. Es la variante que se puede explorar en el simulador. Se puede pasar de recta a giro sin volver al centro.
- **Bloquear la primera maniobra hasta volver al centro** también evita oscilaciones. Obliga a soltar para cada giro y un mal inicio queda bloqueado. Sería la opción más rígida.

El eje dominante por sí solo perdería intensidad en las diagonales. El prototipo calcula la distancia al centro con ambos ejes y la limita a 127. Respeta el reposo actual de ±10 en ambos ejes. Fuera de él aplica `máx(1, redondear(50 × (radio − 10) / 117))`. La distancia se calcula en unidades HID sin normalizar cada eje por separado.

| Recorrido | Magnitud si se usa el eje mayor normalizado | Magnitud con radio, igual en ambos lados |
| --- | --- | --- |
| 25 % | 5–9 | 9–10 |
| 50 % | 15–23 | 23 |
| 75 % | 24–36 | 36–37 |
| 100 % | 34–50 | 50 |

El redondeo de los bytes explica las pequeñas variaciones. Un toque corto todavía puede pedir menos de lo que necesitan los motores para arrancar. Si la intención fuese eliminar también ese caso, habría que elegir entre un mando digital a potencia fija y un mínimo de salida calibrado en suelo. Ninguno se da por decidido.

## Cuánta tolerancia dar al pulgar

Para el cuadrante superior derecho, desde reposo gana el eje de mayor desplazamiento. En empate exacto el ejemplo prioriza giro. Es una elección provisional. Partiendo de recta se entra en rotación al llegar a unos 52° y desde rotación se vuelve a recta al bajar de unos 38°. El criterio se refleja en los otros tres cuadrantes. Volver a la zona de reposo olvida la elección. La primera lectura al salir por una diagonal sigue siendo ambigua.

Se inició cada serie avanzando y se alternaron dos ángulos diez veces. Se cuentan cambios de **orden** antes de las rampas. Las oscilaciones son sintéticas y no describen el pulso del usuario.

| Margen a cada lado de 45° | 42° ↔ 48° | 39° ↔ 51° | 36° ↔ 54° | Primer cambio en barridos de ida / vuelta |
| --- | --- | --- | --- | --- |
| 0° | 19 | 19 | 19 | 45° / 44° |
| 4° | 0 | 19 | 19 | 49° / 41° |
| 7° | 0 | 0 | 19 | 52° / 38° |
| 12° | 0 | 0 | 0 | 57° / 33° |

Siete grados es un punto de partida para comparar. Doce filtra más oscilación y también obliga a desplazar más el pulgar al cambiar de intención. El resultado depende del recorrido real del mando y de la cuantización de los ejes.

## El cambio de sentido merece una prueba separada

Incluso si la consigna es simétrica, las rampas independientes de [wheel_output.py](../../luxos/pico/wheel_output.py) mantienen un lado al 50 % mientras el otro invierte. El experimento reutiliza `WheelOutput` como rampa común. Al cambiar de maniobra reduce los dos lados a cero, mantiene los 80 ms de inversión y sube con los signos nuevos. Al soltar el stick corta inmediatamente. No introduce límite de duración para una maniobra sostenida.

| Tiempo desde la primera orden de giro | Rampas independientes | Rampa común |
| --- | --- | --- |
| Antes | +50 / +50 | +50 / +50 |
| 0 ms | +50 / +34 | +34 / +34 |
| 40 ms | +50 / +18 | +18 / +18 |
| 80 ms | +50 / +2 | +2 / +2 |
| 120 y 160 ms | +50 / 0 | 0 / 0 |
| 200 ms | +50 / −16 | +16 / −16 |
| 320 ms | +50 / −50 | +50 / −50 |

Con pasos ideales de 40 ms el coste es una breve pausa al cambiar de maniobra. La pausa se produce durante el cambio, incluso si se salta directamente de arriba a la derecha. Mantener el stick fijo en la diagonal no la repite.

Para ver el límite del método se recorrió todo el borde tres veces seguidas, midiendo la última vuelta. A una vuelta por segundo solo 3 de 25 muestras estaban a plena consigna y en 8 ambas salidas estaban a cero. A una vuelta cada cuatro segundos eran 68 de 100 a plena consigna y 8 a cero. Si se cambia de maniobra rápidamente, se pasa buena parte del tiempo en las rampas. Esto puede sentirse distinto a dirigir Lux con curvas.

## Reproducir sin hardware

Desde la raíz de Lux, con Python 3 y sin dependencias externas.

```powershell
python experiments/desktop/stick-sectors/simulate.py --html
Start-Process .\experiments\desktop\stick-sectors\dist\stick.html
```

[El programa](../../experiments/desktop/stick-sectors/simulate.py) importa las fuentes locales de cálculo sin ejecutar el bucle de la Pico. Comprueba los 65 536 pares de bytes con cinco antecedentes, el reparto PWM con el mapa temporal, las 16 combinaciones entre maniobras y varias interrupciones de rampa. Los números publicados corresponden a la revisión indicada arriba. Cambiar las fuentes importadas puede cambiar la referencia.

[La plantilla](../../experiments/desktop/stick-sectors/template.html) muestra objetivos antes de rampas. El HTML generado incluye todos los datos y funciona sin red. Arrastrar recuerda la maniobra previa de la propuesta. Los botones permiten variar ese antecedente sin mover el punto. La columna RC50H siempre parte del centro. Para el análisis temporal se utiliza la salida de consola.

Quedan abiertas la preferencia del usuario al iniciar en una diagonal exacta, la sensación de la pausa y la tracción real. Cualquier ensayo en suelo se coordinará aparte.
