# Altavoces, entrada USB y Piper

**Alcance.** Tarjeta de audio USB, altavoces del kit, voces Piper y transcripción con Whisper.cpp.

**Estado.** Montaje confirmado el 20/12/2026. Mezclador leído el 20 y el 21. Cuatro tomas reales sin recorte. Pendiente aislar la recuperación del AGC. El registro de Sharvard es histórico.

## Montaje y comprobación

La Unitek Y-247A se conecta por USB a la Pi 5. El micrófono desmontable del BlackShark V2 se conecta a su entrada. El ampli PAM8403 va conectado al jack de salida de la Unitek mediante un adaptador Dupont a jack. No lleva conexiones directas a la Pi.

| Pines del PAM8403 | Conexión |
| --- | --- |
| Entrada `L G R` | Canal izquierdo, masa de señal y canal derecho del jack estéreo de la Unitek. |
| Salida `L − +` | Altavoz izquierdo, con su pareja de Dupont. |
| Salida `R + −` | Altavoz derecho, con su pareja de Dupont. |
| Alimentación `+ −` | 5 V y retorno. Se pueden tomar del hub USB externo con su propio cargador o de la salida de 5 V de la powerboard alimentada con una pila de 9 V. |

Orden de pines visto de frente en la imagen aportada. Identifica los terminales por las marcas de la placa. Los dos bornes de cada altavoz van a su canal de salida. La `G` de entrada es la masa de señal del jack.

En la Pi, `arecord -l` y `aplay -l` enumeran captura y reproducción. `wpctl status` muestra los dispositivos de PipeWire. La Unitek puede presentar ambos puertos con disponibilidad de jack desconocida. En **Audio**, revisa el volumen y silencio de la tarjeta y usa [Prueba de altavoces](../../luxos/web/README.md#speaker-test) al 50 %. Si la tarjeta aparece pero la prueba no se oye, comprueba la alimentación del ampli y el cable entre tarjeta y ampli. Si solo suena baja una voz concreta, compara con el mismo volumen de tarjeta para separar nivel del motor y salida física.

## Captura, ganancia y AGC

La conversación usa `plughw:CARD=Device,DEV=0`. Para consultar la entrada sin grabar ni alterar la selección, en la Pi:

```sh
arecord -l
amixer -c Device sget Mic
amixer -c Device sget 'Auto Gain Control'
```

El 20/12/2026, ALSA indicó captura del micro encendida, paso 35 (100 %, +23 dB), monitor de reproducción del micro apagado y control automático de ganancia (AGC) activado. El 21/12 se volvió a leer el interruptor de AGC activado. Si cambia la tarjeta, identificarla de nuevo antes de interpretar el mezclador. Un 100 % en este control indica la posición de la ganancia. Para determinar si la señal recorta hacen falta las muestras.

El [detector](../../luxos/pi5/modules/conversation/detector.py) normaliza una copia del candidato al nombre para Vosk con objetivo de pico 26 000 y multiplicador máximo 10. Ese paso no cambia el mezclador ni aplica la misma normalización a toda la petición para el STT. El estado de AGC tampoco demuestra qué causó un fallo de transcripción.

### Tomas recuperadas del 20/12/2026

Se cotejaron las salidas numéricas originales de las 15:14–15:18, hora de Madrid. Cuatro capturas en RAM de 24 s con ALSA directo `hw:CARD=Device,DEV=0`, mono, 48 kHz, S16_LE y ganancia de captura +23 dB. Se midieron pico y RMS por segundo antes de remuestrear. Los máximos de cada columna corresponden a su toma.

| Toma | AGC | Pico dBFS | Mayor RMS de 1 s en dBFS | Muestras recortadas |
| --- | --- | ---: | ---: | ---: |
| Voz habitual | Sí | −17,0 | −34,6 | 0 |
| Voz habitual | No | −31,0 | −46,0 | 0 |
| Repetición | Sí | −20,5 | −35,4 | 0 |
| Dos intervenciones, prueba de voz fuerte | Sí | −12,4 | −29,7 | 0 |

En los 96 bloques no hubo muestras a escala completa ni por encima de −1 dBFS. Sin AGC el pico quedó entre 10,5 y 14 dB por debajo de las tomas habituales con AGC. También bajó el fondo. Son frases distintas y no permiten afirmar que cambie la precisión del STT.

En la última toma los tramos alcanzaron −19,7 y −12,4 dBFS en ese orden. El segundo fue más fuerte. Queda por aislar si una frase fuerte atenúa una normal inmediatamente posterior. Al terminar se restauró AGC encendido. No se guardó audio ni consta un cotejo de transcripciones por motor en esa serie.

### Retomar las pruebas de voz

1. Acordar con el usuario cuándo empezar, la frase y la posición. Anotar fecha, versión de LuxOS, tarjeta, distancia, motor STT, pausa y seguimiento. Revisar la [invocación](../luxos/voice-activation.md#comportamiento-vigente). Evitar dos lectores simultáneos de la entrada.
2. Comparar voz habitual y fuerte a igual distancia. Registrar antes y después el paso del mezclador y AGC. Por toma, medir pico, nivel eficaz (RMS), fracción de muestras próximas a escala completa y duración de tramos a tope. Separar silencio de voz. Conservar métricas agregadas y respetar la política de audio. No activar filtros ni guardar audio ambiente.
3. Si se autoriza variar AGC o ganancia, cambiar solo uno, repetir la misma serie, restaurar la lectura de partida y verificarla al acabar. Si no hay serie comparable, dejar abierta la causa.
4. Si se evalúa el turno completo, separar final de voz, cierre por silencio, transcripción final, primer texto de respuesta, primer audio generado y comienzo audible. Contrastar lo dicho con lo transcrito, sin atribuir al motor un fragmento que nunca se capturó. Véanse las [pruebas y límites de latencia](../luxos/conversation-latency.md#pruebas-de-conversación--20-de-diciembre).

## Registro

Se comprobó la reproducción de audio por la tarjeta **Unitek Y-247A** y los altavoces del kit. Piper reprodujo el mismo texto con Davefx y Sharvard. El usuario eligió **`es_ES-sharvard-medium`**, que pasó a la configuración de Lux. Whisper.cpp transcribió una muestra en español de 8 segundos por la entrada USB en unos 4,6 segundos en una prueba inicial. Esa medición es una referencia de aquel montaje. El [plan conversacional](../../archive/documents/conversation-prototype-plan.md) conserva el diseño original y la [guía de recuperación](../installation/recovery.md) indica las versiones e instalación.
