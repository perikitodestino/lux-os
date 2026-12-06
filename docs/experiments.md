# Experimentos de LuxOS

Registro de las pruebas en la protoboard, la Pico y la Pi 5. Cada ficha conserva el montaje conocido, lo que se observó y el punto desde el que se puede retomar. El [estado actual](current-state.md) describe los servicios y periféricos de Lux. Las pruebas que tienen código propio viven en `experiments/`.

Al cerrar una prueba, actualiza su ficha con los pines, la alimentación, el resultado y un enlace al script si existe. Deja aquí lo aprendido cuando una función pase a Lux y apunta a la documentación del módulo que la incorpora.

## Sensores de movimiento

### PIR de movimiento · HC-SR501

**Estado al 6 de diciembre de 2026.** Detección comprobada en banco. El PIR sigue siendo un experimento independiente de LuxOS. Queda por caracterizar qué provoca los disparos que no se asociaron a un gesto.

#### Montaje y diagnóstico

- El montaje comprobado lleva **5 V de un hub USB con cargador propio** a `VCC`, `GND` común entre el hub, el PIR y la Pico WH, y `OUT` a **GP8**. El usuario midió 5 V entre `VCC` y `GND` del PIR conectado. Para alimentar la protoboard reutilizó temporalmente el cable que alimentaba el amplificador de Lux y dejó los altavoces sin alimentación.
- El LED verde externo usa **GP20**, una resistencia de **220 Ω en serie** y retorno a masa común. El primer Morse encendió el indicador GP20 de la Freenove pero el LED externo no se vio. Hubo un posible puente de la resistencia al compartir nodo con el ánodo. El LED externo sí parpadeó al unir su retorno al GND de la Pico. Así se descubrió que el PIR tampoco compartía masa con la Pico en las primeras lecturas. El Morse volvió a verse con la alimentación del hub.
- La polaridad de los carriles depende de cómo se orienta la powerboard. El usuario vio **−5 V** al medir inicialmente y comprobó que la posición adecuada de la placa era en el otro extremo de su protoboard. Corrigió el cableado. No quedó demostrado que el PIR llegara a recibir polaridad inversa.
- Con la pila SABE de **9 V**, recién sacada del blíster, se midieron **3,5–3,6 V** con el PIR y alrededor de **3,5 V** también sin él. Tras dejar apagada la powerboard un minuto, el mismo punto volvió a medir unos **4,95–5 V** y cayó de nuevo a **4,5 V**. Con la placa encendida se observó en la entrada una caída desde **5,25 V**. La pila dio **7,10 V** recién desconectada y **7,9 V** tras reposar. Quedó demostrada la caída en la alimentación. No se midió el consumo de la placa ni se probó otra pila, así que la causa entre pila y módulo queda abierta. Se continuó con el hub.

#### Lecturas y pruebas físicas

| Prueba | Resultado |
| --- | --- |
| Dos lecturas iniciales sin masa común | La primera, de 40 s, mostró cuatro intervalos altos de 5,91–6,97 s y pulsos breves. En la segunda, GP8 empezó alto, bajó a los 3,03 s y volvió a subir a los 7,65 s, con más cambios después. La primera se lanzó sin un gesto coordinado. Estas lecturas no validan la detección del PIR. |
| Masa común con powerboard | GP8 se mantuvo en 0 durante 60 s. Más tarde se comprobó que la alimentación de la powerboard caía incluso sin el PIR. |
| Hub USB, primera tanda | El usuario vio el LED fijo y midió **3,3 V** en `OUT` mientras el sensor estaba alto. No se recuperó la salida serie de esa ejecución. |
| Hub USB, tanda de seis minutos | GP8 empezó en 0. Hubo tres intervalos altos de unos **92 s**. El usuario confirmó que provocó el segundo y el tercero pasando la mano. El origen del primero quedó sin confirmar. |
| Ajuste del retardo casi al mínimo | En la siguiente tanda de seis minutos se registraron primero intervalos de **92,2 s** y **16,8 s**, seguidos de pulsos de **0,92–0,94 s**. La repetición de 60 s empezó y terminó en 0 y registró **nueve encendidos de 0,921–0,942 s**. El usuario vio respuesta a sus movimientos y también destellos sin una pasada deliberada. No se clasificó individualmente cada disparo. |

#### Qué significa la señal

El LED refleja el estado de `OUT`. El PIR se activa al detectar cambios de infrarrojo, y su temporizador determina cuánto permanece alto. Una mano quieta puede seguir delante cuando el LED se apaga. Retirarla puede provocar otro disparo. El pin informa de una activación y no identifica si alguien entró, se quedó o salió. El potenciómetro de tiempo cambia la duración del nivel alto. En modo `H`, una nueva detección puede renovar el retardo. No se comprobó la posición del jumper de esta unidad. [Funcionamiento del HC-SR501](https://make.cs.umass.edu/uc/pir.html)

Para Lux se comentó como opción usar el **PIR con el robot parado** para disparar una comprobación con la cámara CSI. Para el primer chasis se propuso **ultrasónico frontal + cámara**, con distancia en la Pico y vídeo en la Pi. Encoders, si los motores disponen de ellos, y giroscopio quedaron como opciones para estimar el movimiento del chasis. Son propuestas de integración pendientes de elegir y probar.

#### Cómo repetirla

La Pico ejecuta [read_pir.py](../experiments/pir/read_pir.py) en RAM durante 60 s. Lee GP8 cada 20 ms y refleja el nivel en GP20. La Pi 5 solo abre el USB y recoge la salida con [run_on_pi.py](../experiments/pir/run_on_pi.py), que requiere pyserial y usa el REPL del instalador en `~/.local/share/lux-os/pico/deploy_pico.py`. Copia ambos archivos juntos a la Pi, identifica la Pico en `/dev/serial/by-id/` y comprueba el propietario del puerto. Si LuxOS está activo, ejecútalo como en el ejemplo desde la carpeta de los scripts, sustituyendo la ruta del dispositivo por la que corresponda.

```bash
(
  set -e
  systemctl --user is-active --quiet lux-os
  trap 'systemctl --user start lux-os' EXIT
  systemctl --user stop lux-os
  python3 run_on_pi.py /dev/serial/by-id/NOMBRE_DE_LA_PICO
)
systemctl --user is-active lux-os
```

Cada línea `PIR` de una transición indica los milisegundos desde el inicio y el nivel lógico. El firmware del pulsador permanece en la Pico y el lanzador la reinicia al salir. Se verificó que el servicio de Lux volvió a estar activo. Para una prueba comparativa, confirma con el usuario cuándo empieza, registra primero la escena quieta y marca el momento de un único gesto. Contrasta el encendido y el apagado con el registro y anota los ajustes físicos. El LED es la referencia visual para que el usuario pueda moverse sin tener que sujetar el multímetro.


## Electrónica de la Pico

### GPIO, LED y Morse

Se probó encender y apagar **GP16** en la Pico WH y el usuario confirmó que se iluminaba el indicador que esperaba en la placa de pines. Se ejecutó un «hello world» en Morse y se detuvo a petición del usuario. La prueba sirvió para comprobar el GPIO y el flujo de MicroPython y Thonny. GP16 se reutilizó en las pruebas de sensores.

Se ejecutó «HELLO WORLD» en Morse por **GP20** como comprobación del LED verde con **220 Ω** en serie. La Pico confirmó que completó la secuencia y LuxOS volvió a quedar activo. El usuario vio encenderse el indicador GP20 de la Freenove en la primera ejecución. Se repitió la secuencia tras revisar el cableado del LED externo y la Pico volvió a confirmar que la completó. En la tercera ejecución el LED externo parpadeó tras conectar su retorno al GND de la Pico. Antes estaba conectado al GND de la powerboard, que no estaba unido al de la Pico.

### Ultrasonidos y divisor de tensión

- **Montaje.** `Echo` en **GP16**, `Trig` en **GP18** y alimentación del módulo desde VBUS. El divisor de Eco usó dos resistencias de **10 kΩ** iguales, con unos **2,5 V nominales** a la entrada de la Pico al partir de una salida de 5 V.
- **Observado.** Al acercar la mano la distancia bajaba y seguía el movimiento. Sin la mano se repetían lecturas alrededor de 175–180 cm en una de las orientaciones. A ciertas distancias y ángulos aparecían saltos y «Sin eco válido». Esos datos demuestran una reacción a objetos, con precisión sin caracterizar.
- **Estado.** La prueba se cerró y el sensor y el divisor se retiraron. En una nueva prueba, medir contra una superficie plana a una distancia conocida permite comparar el eco antes de atribuir los saltos a una causa.

### LCD1602 I²C de Freenove

- **Montaje.** Módulo marcado `1602IIC`, dirección **`0x27`**, **I²C0** con SDA en **GP4** y SCL en **GP5**. El primer programa falló al importar `I2C_LCD`, que no estaba disponible en la Pico.
- **Primera prueba.** A **3,3 V** se confirmó el texto leyendo la memoria de la LCD. En la foto solo se distinguía bien al realzar el contraste. Con VBUS y solo alimentación aparecieron bloques negros nítidos. En esa prueba se midieron alrededor de **4,8 V** en las líneas I²C del módulo alimentado a 5 V.
- **Reprueba del 6 de diciembre de 2026.** El usuario conectó el módulo a VBUS, GND, GP4 y GP5 con la Pico WH por USB al PC. Se ejecutó una prueba en RAM desde COM3 que manejó el PCF8574 directamente, sin depender de `I2C_LCD`. El controlador devolvió las dos filas del mensaje exactas al leer su memoria. Quedó pendiente la confirmación visual con esa alimentación.
- **Restauración.** Al terminar se reinició MicroPython y se comprobó que la Pico volvió a emitir `LUX1` con su programa del pulsador. La prueba dejó el texto en la memoria de la pantalla mientras siguiera alimentada.

### DHT11 y panel de temperatura · Pico Clima

- **Montaje.** DHT11 con datos en **GP16** y palanca de habilitación en **GP17**. El usuario dejó ON a la izquierda y OFF a la derecha. La Pico WH sirve las lecturas por Wi-Fi. El PC las consulta y registra en SQLite. El panel Astro/React muestra temperatura, humedad e histórico.
- **Observado.** Hubo mediciones reales. La Pico dejó de pedir medidas al DHT11 con la palanca en OFF y retomó el muestreo al volver a ON. El usuario comprobó el cambio casi al momento en la web. El panel recibe eventos del servidor y actualiza la vista sin recargarla.
- **Estado.** Experimento independiente archivado bajo [experiments/dht11](../experiments/dht11/README.md). La Pico de Lux pasó a servir el botón por USB. El proyecto original de Windows se conserva como copia de trabajo previa a la integración en el repositorio.

#### Arranque del experimento en Windows

Con Node.js 24 o superior y pnpm, arranca desde `experiments/dht11/` con estos comandos.

```powershell
pnpm install --frozen-lockfile
pnpm build
pnpm start
```

El panel abre en `http://127.0.0.1:4321`. `pnpm start` arranca el panel y el colector. Cerrar la pestaña deja la recogida en marcha mientras siga el proceso. Tras reiniciar Windows se vuelve a iniciar con `pnpm start`. `pnpm dev` sirve el frontend en desarrollo con acceso al mismo historial local.

El [firmware](../experiments/dht11/pico/main.py) usa `wifi_config.py` con `SSID` y `PASSWORD`, configurado localmente en la Pico. Arranca al encender la placa y sirve `/dht11` y `/status` en el puerto `8080`. PC y Pico deben poder comunicarse en la misma red. Una vez instalado, el USB puede quedar solo como fuente de alimentación. Si cambia la IP, actualiza `ip` en el `data/device.json` del experimento. El colector vuelve a leerlo al consultar y la IP también aparece en la consola serie de la Pico al reiniciar. Desde Thonny, Ctrl+C interrumpe el programa y reiniciar la placa vuelve a iniciarlo.

El colector registra una lectura cada diez minutos en `data/readings.sqlite`, comprueba la palanca aproximadamente cada segundo y reintenta una lectura fallida a los 30 segundos. El historial persiste entre arranques. La recogida depende de que el PC esté encendido y el colector en marcha.

### Servo de plástico y montura para cámara

Se probó un servo de banco con **5 V del hub USB** y masa común con la Pico. El servo se movió al corregir la alimentación, pero las pruebas de centro y recorrido, incluido recolocar la paleta, quedaron sin una calibración repetible. Se retiró ese servo. El soporte de dos ejes y la opción SG92R quedaron como punto de partida para otra prueba. El seguimiento facial y los mandos en el panel forman parte del [trabajo pendiente](backlog.md).

### Pulsador y LED de grabación

Se hicieron pruebas de pulsación y LED con la Pico conectada al PC y después a la Pi. Se consolidó el montaje de **GP14** con pulsador a GND y **GP15** con LED verde y resistencia de **220 Ω**. Se pasó de reflejar directamente el botón a encender el LED cuando la Pi confirma la grabación. El resultado se incorporó al [firmware del botón](../pico/main.py) y al [modo de conversación](conversation-usage.md).

## Audio y conversación en la Pi

### Altavoces, entrada USB y Piper

Se comprobó la reproducción de audio por la tarjeta **Unitek Y-247A** y los altavoces del kit. Piper reprodujo el mismo texto con Davefx y Sharvard. El usuario eligió **`es_ES-sharvard-medium`**, que pasó a la configuración de Lux. Whisper.cpp transcribió una muestra en español de 8 segundos por la entrada USB en unos 4,6 segundos en una prueba inicial. Esa medición es una referencia de aquel montaje. El [plan conversacional](conversation-prototype-plan.md) conserva el diseño original y la [guía de recuperación](recovery.md) indica las versiones e instalación.

### Voz de escritorio en Rust

El [prototipo Rust](../experiments/desktop-voice/) envía texto desde una interfaz Windows por SSH al script [lux-dice](../experiments/desktop-voice/lux-dice), que se lanza bajo demanda en la Pi. Se compiló la versión release y se abrió la ventana. La orden SSH equivalente sí reprodujo voz. El último clic de envío desde la GUI quedó sin verificación completa. La herramienta posterior de [mensajes de voz](../tools/voice-messenger/README.md) envía audio grabado y tiene su propia guía.

### Conversación y activación por nombre

- El prototipo de pulsador, ALSA, Whisper, respuesta de texto, memoria conversacional y Piper llegó a una prueba de voz completa. Su código se integró en [modules/conversation](../modules/conversation/). El [plan original](conversation-prototype-plan.md) queda como referencia histórica.
- Se probó activar diciendo «Lux», la prueba falló y el usuario pidió restaurar la conversación con el botón físico. El ensayo queda retirado. Cualquier reanudación debe comprobar detección del nombre, falsas activaciones y convivencia con reproducción. Los asuntos de personalidad y la historia cortada se mantienen en el [trabajo pendiente](backlog.md).

### Tono y saludo de Lux

El 6 de diciembre de 2026 se ejecutó [Dialogue](../modules/conversation/dialogue.py) en la Pi con Luna y bases temporales. La primera versión omitió los emojis y seguía usando el nombre de su interlocutor como muletilla. Una revisión de [identity.txt](../modules/conversation/identity.txt) aclaró cuándo usar el perfil personal y cómo responder a «Luz» incluso si el historial contiene saludos que corrigen el nombre. Las seis pruebas de [regresión](../tests/) pasaron en la Pi.

Con el ajuste, las dos variantes del saludo devolvieron «Sí, aquí estoy». También se comprobaron charla casual, una orden de movimiento que Lux aún no puede ejecutar, un cambio de tema después de una historia simulada y una pregunta explícita sobre el perfil. Las seis respuestas llegaron sin emojis. Piper sintetizó el saludo y la reproducción lanzada desde la Pi se oyó en el altavoz. Se verificó el arranque del servicio y la conexión con la Pico tras el despliegue. Queda por probar el turno con el botón y el micrófono de uso normal.

## Cámara y pruebas del panel

- **Cámara CSI.** Se comprobó una captura en la Pi y más tarde el usuario recibió y vio una foto tomada desde el panel. El resultado se integró en la [vista de cámara](../modules/web/README.md), con directo MJPEG y captura a demanda. Pendientes las pruebas con montaje pan/tilt y seguimiento.
- **Entorno web.** Sin un servicio permanente se hizo una prueba temporal en la Pi con Astro **7.4.14**, React **19.3.1**, `@astrojs/react` **7.1.9** y `@astrojs/node` **11.1.15**. Compiló con salida de servidor y respondió en localhost con un componente React y una ruta JSON. El proyecto temporal se cerró. El panel definitivo se documenta en el [entorno web](web-environment.md).
