# Conversación de Lux

**Alcance.** Panel, configuración persistente, turnos y modelos.
**Estado.** La Pi captura y reproduce el audio. El control web funciona sin la Pico y el firmware RC ya no tiene pulsador físico.

Desde la instalación activa usa `cd ~/Lux/luxos/current/pi5` para los comandos Python.

Para recuperar el historial, el perfil o el código de voz consulta [la carpeta del personaje](../../character/README.md).

## En la Pi

**Relatos y recuperación desde el 19 de diciembre.** Se ha retirado el corte automático de un minuto. La ventana entre intervenciones se aplica al esperar que empieces. Una vez hablando cuenta la pausa elegida. El motor procesa fragmentos internos y el diálogo recibe una petición. La duración práctica depende del almacenamiento temporal, la cola de reconocimiento y el contexto del modelo.

Si falla el reconocimiento, «reintenta» puede reutilizar la última petición aceptada durante cinco minutos. Solo permanece en RAM para recuperación, hasta el siguiente turno o el apagado. Quedan fuera el ambiente, las cancelaciones y el modo pez. La captura normal sigue usando ficheros temporales privados que se limpian al terminar. Si falla la generación, el reintento pertenece a la petición actual. Si falló la salida y el texto está completo, se reproduce localmente. Tras oír parte de una respuesta se puede repetir desde el principio. En respuesta única vuelve a invocar a Lux o usa el panel.

Las correcciones y olvidos requieren un tema exacto normalizado. Una conversación nueva mantiene acceso a la memoria histórica. La simulación se selecciona expresamente. La ausencia de credencial no cambia el destino de los recuerdos. El modo efectivo se comprueba por el socket y la configuración permite reintentar un cambio pendiente. Una pantalla desactualizada debe renovarse antes de abrir otra sesión.

[Validación y límites de la auditoría](conversation-audit-2026-12-19.md#seguimiento).

**Pausa al hablar.** En Configuración → Conversación, elige 1 s, 2 s, 3 s, 4 s o 5 s de silencio antes de enviar una petición por voz. El cambio se aplica desde la próxima intervención en ambos modos de invocación. El botón manual sigue terminando la captura al soltarlo.

**Una respuesta o Conversación.** En Configuración → Conversación → Al decir «Lux», el modo inicial pide el nombre por turno. Conversación abre el micro después de cada respuesta automática y espera 15 s por defecto, ajustables entre 5 y 60 s. «Hasta luego», «adiós, Lux» o «terminamos» cierran con despedida local. El silencio cierra sin sonido. Se conserva el historial. Botón manual y Live mantienen su funcionamiento.

**Invocar por voz.** En Configuración → Conversación, activar «Activar al decir Lux» para escuchar localmente en clásico. El botón manual funciona también con detección apagada. La prueba silenciosa sustituye la detección normal y muestra el contador desde el inicio del servicio en Conversación. Al terminar la prueba queda apagada. El ajuste persiste aunque se cierre el navegador. [Detalles y límites](voice-activation.md).

**Configuración → Conversación** controla `lux-voice.service`. Los archivos `~/Lux/config/conversation/enabled` y `mode` guardan el encendido y el modo por separado. Sin ajustes guardados la conversación queda apagada y el modo predeterminado es el clásico. Si la voz está apagada, cambiar el modo solo guarda la elección. Si está funcionando, cambiar el modo reinicia esa unidad y cierra cualquier turno abierto.

- Estado del servicio con `systemctl --user status lux-voice.service`.
- Preferencia guardada con `python3 -B main.py --conversation status`.
- Eventos de la prueba con `journalctl _SYSTEMD_USER_UNIT=lux-voice.service -n 40`.
- Para cambiar el modelo de pulsación mantenida, crea `~/Lux/config/conversation/model` con el identificador de modelo.
- Ambos modos leen la clave de `~/Lux/config/secrets/openai.key` al comenzar un turno o sesión. Usa un fichero accesible solo por el usuario de Lux.
- Los diálogos simulados se guardan en dialogo-pruebas.sqlite3. La memoria real utiliza dialogo.sqlite3.


## Editar cómo habla Lux

El tono y la identidad viven en [identity.txt](../../luxos/pi5/modules/conversation/identity.txt) y el estado del robot en [hardware.txt](../../luxos/pi5/modules/conversation/hardware.txt). GPT-Live usa [live_identity.txt](../../luxos/pi5/modules/conversation/live_identity.txt). Edita las fuentes en el PC y sigue el [despliegue verificado](../installation/deployment.md). Si está apagada, se leerán la próxima vez que el usuario la encienda.

Al cambiar estos archivos actualiza también el espejo de `character/source/` con `python character/tools/sync_sources.py`. En el mismo commit quedan las fuentes operativas de LuxOS y su copia en la carpeta del personaje.

La Pi puede cargar un perfil personal desde `~/Lux/character/profile/profile.txt`. Este archivo UTF-8 es opcional y tiene permisos `600`. Su respaldo se guarda en la sección privada de la carpeta del personaje. La conversación normal puede usar sus datos cuando sean pertinentes. El modo pez conserva la identidad y el estado del robot y omite el perfil personal. Al editar el perfil, usa `systemctl --user try-restart lux-voice.service` si la conversación está activa.

## Hablar

El acceso **Hablar con Lux** del resumen o la entrada **Conversación** del menú abre el control web. La grabación empieza solo al accionarlo. Si falta un dispositivo de audio, se ofrece acceso a Audio. El panel usa el modo elegido en **Configuración**. En pulsación mantenida, espera a ver **Grabando** antes de hablar. En GPT-Live, **Iniciar conversación** y **Terminar conversación** abren y cierran una sesión. Si se pierde el contacto con la pestaña que inició la captura o sesión, la Pi cierra esa entrada.

Para un turno clásico más largo, pulsa **Mantén pulsado para hablar** y desliza hacia arriba antes de soltar, o selecciona **Grabar sin mantener**. Cuando acabes, usa **Enviar grabación** para pedir la respuesta o **Cancelar** para descartar el audio.

- **Pulsación mantenida.** Pulsa y espera a ver Grabando, habla y suelta para recibir la respuesta. En este modo Lux puede guardar recuerdos, abrir una nueva conversación o activar el modo pez.
- **GPT-Live 1.1.** Pulsa y suelta. Después de «Activado» puedes hablar varios turnos. Una segunda pulsación corta el micrófono y el audio de salida. El aviso local dice «Desactivado» al cerrar. GPT-Live mantiene el hilo durante esa sesión y usa el perfil local cuando existe. El historial SQLite pertenece al modo de pulsación mantenida.

En `[playback]` de `~/Lux/config/config.toml`, `live_volume` ajusta solo la voz de GPT-Live. Los avisos locales usan `volume`. Si falta `live_volume`, ambas pistas usan `volume`.


## Evidencia del panel

La integración inicial cefc072 se probó con controladores y audio simulados. El usuario validó Live en la Pi. La corrección 9297be9 de clásico completó un turno sintético. Se conserva pendiente un turno específico de regresión con micrófono real. La grabación bloqueada aa5bc4c se probó en navegador con ratón, tacto emulado y API simulada, incluyendo envío y cancelación. La pestaña mantiene el control renovando su turno. En f4008ab se comprobó que la preferencia apagada impedía arrancar voz incluso mediante systemd.

### Histórico de las dos primeras voces · 18 de diciembre de 2026

La primera versión permitía elegir Sharvard Medium o CarlFM X-Low. La preferencia persistía entre reinicios y modos. La [comparativa personal](#comparativa-personal-de-voz--19-de-diciembre) recoge el catálogo y los avisos actuales.

Probado en la Pi con configuración aislada y reproducción silenciada. Ambas selecciones se guardaron y Piper generó WAV a 22 050 y 16 000 Hz respectivamente. Queda la comparación de escucha.

[Plan de reducción de latencia](conversation-latency.md) con mediciones, pruebas y criterios de aceptación.

### Respuesta progresiva

En la Pi, dentro de [modules.conversation] de ~/Lux/config/config.toml, progressive_stt = true adelanta bloques por pausas, sentence_playback = true reproduce por frases y stream_text = true permite enviarlas a la síntesis elegida durante la generación si está activa la salida por frases. Con stream_text = false se espera el texto entero. Con sentence_playback = false se usa el recorrido anterior de texto y WAV completos. adaptive_context = false conserva el contexto acústico habitual. Requiere pw-cat de PipeWire además de pw-play.

El TOML de ejemplo parte con los cuatro ajustes a false. Al comprobar la Pi el 21/12 estaban activos `progressive_stt`, `sentence_playback` y `stream_text`, con `adaptive_context` desactivado. Su efecto depende del motor y la ruta de captura. Comparar con las [mediciones y límites](conversation-latency.md) de la versión correspondiente.

### Histórico de la primera implementación de Piper residente · 18 de diciembre de 2026

El modo clásico precarga una sola voz en un subproceso del entorno lux-tts. Cada síntesis consulta la preferencia del panel y reemplaza el proceso si cambia la voz. Al salir del modo se libera. Cada tres horas se renueva solo el hijo de Piper, esperando a que termine cualquier síntesis en curso. El WAV ya generado puede seguir sonando. La renovación limita la memoria retenida por precaución, sin evidencia de fuga sostenida. Si falla el proceso, se intenta síntesis individual y en el turno siguiente se vuelve a intentar la carga.

En la Pi 5 se probó con intervalo de un segundo, salida WAV silenciosa, ambas voces y terminación forzada del hijo aislado. La frase larga finalizó antes del relevo. Pasaron 25 pruebas en Linux. Servicio activo con Sharvard precargada. Pendiente observar el ciclo real de tres horas y el ahorro durante una conversación.

## Reconocimiento de voz · 19 de diciembre de 2026

En Conversación, modo clásico, el selector guarda en la Pi el modelo para la próxima captura. Whisper Base es el original. Base Q8 y HiTZ Q8 español usan whisper.cpp y el procesamiento progresivo. Faster Whisper Base INT8 adelanta bloques largos y termina el tramo pendiente al cerrar. Solo el motor residente elegido permanece cargado entre turnos. Cambiarlo libera el anterior al quedar libre. Vosk y Silero siguen gestionando la invocación y los silencios. La síntesis de voz es independiente. Las pruebas sintéticas no establecen precisión con la voz del propietario. Véase [recuperación](../installation/recovery.md).

## Comparativa personal de voz · 19 de diciembre

Los selectores de STT y TTS son temporales para comparar cómo entiende Lux a José Antonio y qué voz le convence escuchándola en su entorno. No se pretende mantener todos los motores. Cuando el usuario elija, retirar opciones, adaptadores, pesos y dependencias sobrantes, revisando primero preferencias, bibliotecas compartidas, copias, pruebas y documentación. Una medición sintética no decide la selección.

En Conversación → Voz de Lux, pasa el ratón por Piper, Kitten o Kokoro para ver sus voces a la derecha. En pantalla táctil toca el grupo. Con teclado, abre con Intro, entra con → y vuelve con ← o Escape. La marca ✓ indica el grupo activo y la voz elegida dentro. Phonon y Pocket TTS se eligen directamente. Solo se guarda la preferencia al elegir una voz. La respuesta en curso mantiene la anterior.

Pocket puede tardar más que la duración del audio. «Avisos locales» permite elegir Kitten Pico para Dime, Hasta luego, Activado y Desactivado. Automático conserva Piper para avisos, con la voz clásica de Piper cuando corresponde. La voz remota de Live sigue independiente.

El catálogo de conversación conserva Piper (Sharvard y CarlFM), Phonon, Kitten Mini, Kokoro y Pocket TTS. Kitten Pico se usa para avisos locales. El reconocimiento ofrece Base, Base Q8, HiTZ Q8 y Faster Whisper. NeuTTS y Surus se retiraron.

**Medición histórica en Pi 5, versión b0f07fc.** El 19 de diciembre se generó PCM mono de 16 bits con las 12 voces en serie, verificando el cierre del hijo anterior. Para «Buenos días, Sevilla» con carga en frío se midieron Piper 0,94–1,10 s, Phonon 2,13 s, Kokoro 2,44–2,61 s, Kitten Mini 4,25–4,54 s, y Pocket 20,63 s. Son tiempos de arranque y generación de un WAV corto, no latencias de conversación en caliente. La API con configuración aislada guardó y releyó 17 opciones y rechazó cinco entradas inválidas. El panel activo devolvió las 17 como disponibles. Se probaron los 16 avisos generados con Kitten Pico sin salida física. Queda valorar la calidad a oído y el uso en conversaciones reales.
