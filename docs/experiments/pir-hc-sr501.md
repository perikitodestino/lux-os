# PIR de movimiento · HC-SR501

**Alcance.** PIR en banco con Pico WH y lectura USB desde la Pi 5.

**Estado al 6 de diciembre de 2026.** Detección comprobada en banco. El PIR sigue siendo un experimento independiente de LuxOS. Queda por caracterizar qué provoca los disparos que no se asociaron a un gesto.

## Montaje y diagnóstico

- El montaje comprobado lleva **5 V de un hub USB con cargador propio** a `VCC`, `GND` común entre el hub, el PIR y la Pico WH, y `OUT` a **GP8**. El usuario midió 5 V entre `VCC` y `GND` del PIR conectado. Para alimentar la protoboard reutilizó temporalmente el cable que alimentaba el amplificador de Lux y dejó los altavoces sin alimentación.
- El LED verde externo usa **GP20**, una resistencia de **220 Ω en serie** y retorno a masa común. El primer Morse encendió el indicador GP20 de la Freenove pero el LED externo no se vio. Hubo un posible puente de la resistencia al compartir nodo con el ánodo. El LED externo sí parpadeó al unir su retorno al GND de la Pico. Así se descubrió que el PIR tampoco compartía masa con la Pico en las primeras lecturas. El Morse volvió a verse con la alimentación del hub.
- La polaridad de los carriles depende de cómo se orienta la powerboard. El usuario vio **−5 V** al medir inicialmente y comprobó que la posición adecuada de la placa era en el otro extremo de su protoboard. Corrigió el cableado. No quedó demostrado que el PIR llegara a recibir polaridad inversa.
- Con la pila SABE de **9 V**, recién sacada del blíster, se midieron **3,5–3,6 V** con el PIR y alrededor de **3,5 V** también sin él. Tras dejar apagada la powerboard un minuto, el mismo punto volvió a medir unos **4,95–5 V** y cayó de nuevo a **4,5 V**. Con la placa encendida se observó en la entrada una caída desde **5,25 V**. La pila dio **7,10 V** recién desconectada y **7,9 V** tras reposar. Quedó demostrada la caída en la alimentación. No se midió el consumo de la placa ni se probó otra pila, así que la causa entre pila y módulo queda abierta. Se continuó con el hub.

## Lecturas y pruebas físicas

| Prueba | Resultado |
| --- | --- |
| Dos lecturas iniciales sin masa común | La primera, de 40 s, mostró cuatro intervalos altos de 5,91–6,97 s y pulsos breves. En la segunda, GP8 empezó alto, bajó a los 3,03 s y volvió a subir a los 7,65 s, con más cambios después. La primera se lanzó sin un gesto coordinado. Estas lecturas no validan la detección del PIR. |
| Masa común con powerboard | GP8 se mantuvo en 0 durante 60 s. Más tarde se comprobó que la alimentación de la powerboard caía incluso sin el PIR. |
| Hub USB, primera tanda | El usuario vio el LED fijo y midió **3,3 V** en `OUT` mientras el sensor estaba alto. No se recuperó la salida serie de esa ejecución. |
| Hub USB, tanda de seis minutos | GP8 empezó en 0. Hubo tres intervalos altos de unos **92 s**. El usuario confirmó que provocó el segundo y el tercero pasando la mano. El origen del primero quedó sin confirmar. |
| Ajuste del retardo casi al mínimo | En la siguiente tanda de seis minutos se registraron primero intervalos de **92,2 s** y **16,8 s**, seguidos de pulsos de **0,92–0,94 s**. La repetición de 60 s empezó y terminó en 0 y registró **nueve encendidos de 0,921–0,942 s**. El usuario vio respuesta a sus movimientos y también destellos sin una pasada deliberada. No se clasificó individualmente cada disparo. |

## Qué significa la señal

El LED refleja el estado de `OUT`. El PIR se activa al detectar cambios de infrarrojo, y su temporizador determina cuánto permanece alto. Una mano quieta puede seguir delante cuando el LED se apaga. Retirarla puede provocar otro disparo. El pin informa de una activación y no identifica si alguien entró, se quedó o salió. El potenciómetro de tiempo cambia la duración del nivel alto. En modo `H`, una nueva detección puede renovar el retardo. No se comprobó la posición del jumper de esta unidad. [Funcionamiento del HC-SR501](https://make.cs.umass.edu/uc/pir.html)

Para Lux se comentó como opción usar el **PIR con el robot parado** para disparar una comprobación con la cámara CSI. Para el primer chasis se propuso **ultrasónico frontal + cámara**, con distancia en la Pico y vídeo en la Pi. Encoders, si los motores disponen de ellos, y giroscopio quedaron como opciones para estimar el movimiento del chasis. Son propuestas de integración pendientes de elegir y probar.

## Cómo repetirla

La Pico ejecuta [read_pir.py](../../experiments/pir/read_pir.py) en RAM durante 60 s. Lee GP8 cada 20 ms y refleja el nivel en GP20. La Pi 5 abre el USB y recoge la salida con [run_on_pi.py](../../experiments/pir/run_on_pi.py), que requiere pyserial y usa el REPL del instalador en `~/.local/share/lux-os/pico/deploy_pico.py`. Copia ambos archivos juntos a la Pi, identifica la Pico en `/dev/serial/by-id/` y comprueba el propietario del puerto. Ejecuta el ejemplo desde la carpeta de los scripts y sustituye la ruta del dispositivo. Si la conversación está activa, se para durante la prueba y se recupera al salir siempre que la preferencia siga activada.

```bash
(
  set -e
  if systemctl --user is-active --quiet lux-voice.service; then
    systemctl --user stop lux-voice.service
    trap 'if python3 "$HOME/.local/share/lux-os/main.py" --conversation check; then systemctl --user start lux-voice.service; fi' EXIT
  fi
  python3 run_on_pi.py /dev/serial/by-id/NOMBRE_DE_LA_PICO
)
systemctl --user show lux-voice.service -p ActiveState
```

Cada línea `PIR` de una transición indica los milisegundos desde el inicio y el nivel lógico. El firmware del pulsador permanece en la Pico y el lanzador la reinicia al salir. Se verificó que el servicio de Lux volvió a estar activo. Para una prueba comparativa, confirma con el usuario cuándo empieza, registra primero la escena quieta y marca el momento de un único gesto. Contrasta el encendido y el apagado con el registro y anota los ajustes físicos. El LED es la referencia visual para que el usuario pueda moverse sin tener que sujetar el multímetro.
