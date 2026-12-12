# Lux · Plan del prototipo conversacional

**Alcance.** Referencia histórica de Lux.
**Estado.** Archivado. Las rutas y órdenes originales pueden haber caducado.

**Estado** — Propuesta para revisión. La aprobación de este plan será el punto de partida para preparar el prototipo.

## 1. Objetivo

Hablar con Lux desde la mesa usando únicamente la Pico y la Raspberry Pi 5. Mantienes pulsado el botón físico y el LED verde indica que se está grabando. Al soltarlo, Lux transcribe toda la intervención, recupera el contexto de la conversación, pide una respuesta al modelo de texto y la dice con su voz de Piper. El botón queda disponible para seguir hablando cuando acaba la respuesta. El sistema se ejecuta en la Pi 5 y la Pico se comunica con ella por USB.

El primer prototipo incluirá memoria conversacional y un **modo pez**. La prueba final será mantener una conversación de varios turnos por el micrófono y recuperar una decisión después de reiniciar la Pi.

## 2. Punto de partida

- En la Pi 5, `lux.local`, ya funcionan Piper y la voz `es_ES-sharvard-medium` que usa la app Lux Voz.
- Whisper.cpp con el modelo base multilingüe ya transcribió tu voz en español desde la tarjeta USB Unitek. La prueba fue de 8 segundos y la transcripción tardó 4,6 segundos. Esa medición sirve de referencia para separar el tiempo de Whisper del de la API y de Piper.
- El cableado previsto para la Pico WH es **GP14** para el pulsador a GND y **GP15** para el LED con su resistencia en serie. Los pines físicos son 19 y 20, con GND en el 18. El montaje y la detección de la Pico por USB se comprobarán antes de cargar el programa.
- El prototipo se podrá probar localmente con una respuesta simulada mientras preparas los créditos y la clave de la API. La validación con Luna será una prueba independiente.

## 3. Pulsador, LED y conexión con la Pi

1. **Comprobar el hardware.** Identificar el puerto USB de la Pico y revisar qué programa lleva en la memoria. Guardar una copia de los archivos que haya que tocar antes de instalar el programa del botón.
2. **Programar la Pico en MicroPython.** Leer GP14 con la resistencia interna de pull-up y filtrar el rebote del pulsador. Enviar por USB los cambios de estado de pulsado a suelto y viceversa. La grabación aceptada por la Pi habilita el LED verde mientras el botón siga pulsado.
3. **Implementar la recepción en la Pi.** Abrir el puerto identificado, leer mensajes completos y asociar cada pulsación a una sola grabación. Si llega una notificación repetida, se ignora. Si se desconecta la Pico o arranca con el botón ya pulsado, esperar a que vuelva a estar suelto antes de admitir otra grabación. La Pico apagará el LED al soltar y si se pierde la comunicación con la Pi.
4. **Grabar solo durante la pulsación.** Usar la entrada USB probada para capturar WAV mono a 16 kHz. Al soltar, cerrar la captura y dejar el WAV listo antes de pasarlo a Whisper. La duración la decide el botón. Una pulsación accidental o un audio sin voz devuelve Lux a la espera. Los WAV de trabajo serán temporales.
5. **Completar el turno.** Transcribir en español, consultar el contexto, obtener respuesta y reproducirla con Piper. Durante ese turno, una pulsación adicional se ignora y el LED permanece apagado. Tras terminar la reproducción, se admite otra pulsación. Para la primera versión, una pulsación empieza una frase y soltarla la termina, incluso si haces pausas mientras hablas.

## 4. Identidad, conversación y memoria

| Parte | Cómo la implementaría |
| --- | --- |
| **Identidad** | Un archivo editable con el nombre Lux, español conversacional, humor cuando venga a cuento y respuestas pensadas para oírse. Incluye la meta del coche y el reparto previsto de tareas entre la Pi 5 y la Pico. |
| **Estado del hardware** | Una configuración separada, con capacidades verificadas y funciones futuras identificadas como tales. Se adjunta al modelo para que pueda hablar de su montaje sin mezclar el estado de hoy con el diseño del coche. |
| **Hilo actual** | Guardar turnos completos en SQLite y enviar los últimos intercambios al modelo junto con un resumen de lo anterior. Como punto de partida, usar ocho intercambios recientes y ajustar ese número con las pruebas. Se podrá retomar ese hilo tras reiniciar. |
| **Memoria entre hilos** | Guardar preferencias, hechos y decisiones confirmadas con fecha y referencia al turno de origen. Una opción que estemos valorando sigue siendo una propuesta. Una corrección reemplaza el dato anterior en el contexto que usa Lux. |
| **Recuperación de recuerdos** | Consultar primero las fichas del proyecto y buscar por texto en SQLite con FTS5 cuando haga falta algo antiguo. Incluir unos pocos resultados pertinentes en la petición, por ejemplo asociar «ojitos» a «ultrasonidos». Medir qué consultas fallan antes de decidir si compensa agregar búsqueda semántica. |

El contexto de cada petición se compone en la Pi **en este orden**: identidad, estado del hardware, recuerdos pertinentes, resumen del hilo, últimos turnos y frase actual. El archivo local es la referencia para reanudar la conversación aunque se cambie de modelo.

**Controles que propondría para el prototipo**

- **«Recuerda…»** guarda el dato y Lux repite brevemente qué ha guardado.
- **«¿Qué recuerdas de…?»** recupera los recuerdos asociados y permite comprobarlos.
- **«Olvida…»** pide aclaración si hay varias coincidencias y deja de usar el recuerdo y cualquier copia que estuviera en los resúmenes o en el índice de búsqueda. El historial visible y la memoria reutilizable tienen controles separados.
- **«Nueva conversación»** abre un hilo nuevo que conserva las preferencias y decisiones guardadas.
- **«Activa el modo pez»** abre una conversación en RAM con la identidad y el estado del dispositivo. Puede seguir el hilo actual. Al salir se descarta ese hilo y se recupera el perfil normal.

Si Whisper deja una frase ambigua y afecta a algo que Lux va a guardar o borrar, Lux confirma el dato contigo. Una broma se trata como parte de la conversación. Los controles de memoria tendrán un registro de la acción realizada para poder comprobar su efecto.

## 5. API de texto y reproducción

- Preparar **GPT-6 Luna** mediante la Responses API como primera configuración, con el modelo editable y `reasoning.effort` en `none` para la primera prueba de latencia. Mandar el contexto textual desde la Pi. [GPT-6 Luna](https://developers.openai.com/api/docs/models/gpt-6-luna) · [Estado de conversación](https://developers.openai.com/api/docs/guides/conversation-state)
- Leer la clave desde una configuración local de la Pi con acceso limitado al usuario del servicio. El prototipo tendrá un modo de prueba con respuestas simuladas para recorrer el flujo completo sin créditos.
- Reutilizar Piper y `es_ES-sharvard-medium`. Empezar con respuestas breves y habladas. Medir el tiempo desde que sueltas el botón hasta que oyes la primera palabra, con tiempos separados para Whisper, la API y Piper.
- Si falla la red o la API, Lux avisa por Piper y vuelve a espera. La frase reconocida queda en el hilo local y se podrá reintentar sin añadirla dos veces. En modo pez queda únicamente en la sesión en RAM. Si falla el micrófono o se pierde la Pico durante la grabación, se cierra esa captura y se espera a la siguiente pulsación válida.

## 6. Trabajo previsto tras la aprobación

1. Crear el proyecto del prototipo en `D:\Pico\LuxConversacion`. Incluir el programa de la Pico, el servicio de Python para la Pi, la configuración de identidad y hardware, la base de memoria, el adaptador de la API y las instrucciones de instalación y recuperación.
2. Probar primero la secuencia botón → WAV → Whisper → respuesta simulada → Piper. Usar pulsaciones cortas y largas y comprobar el LED.
3. Completar la memoria y probarla con diálogos de texto reproducibles. Verificar los casos de corrección, olvido, reinicio y modo pez. Usar respuestas simuladas para verificar la aplicación y después Luna para comprobar el comportamiento conversacional.
4. Instalar el servicio en Lux, habilitar su arranque automático y verificar que detecta la Pico hasta si se enchufa después del arranque. Confirmar que el botón y la voz funcionan con el PC desconectado.
5. Cuando esté disponible la clave de la API, pasar del modo de prueba a Luna y mantener una charla real. Registrar qué transcribió Whisper, qué contexto recuperó Lux y el tiempo de respuesta para aislar los fallos.

## 7. Pruebas para darlo por bueno

| Prueba | Resultado esperado |
| --- | --- |
| Pulsar, mantener y soltar | LED verde durante la captura, una transcripción al soltar y una respuesta en voz. |
| Hablar durante más de 8 segundos y hacer una pausa a mitad | Whisper recibe la frase entera y conserva el final. |
| Preguntar «¿y la otra?» después de comparar dos opciones | Lux identifica la referencia a partir del hilo. |
| Guardar la elección del soporte metálico y abrir otro hilo | Lux recuerda esa elección. Las opciones de tracción siguen abiertas. |
| Corregir u olvidar un recuerdo | Lux usa el dato corregido o deja de recuperar el eliminado, incluso al buscar en conversaciones anteriores. |
| Reiniciar la Pi | Vuelve el servicio y se puede recuperar lo acordado sin encender el PC. |
| Entrar y salir del modo pez | Puede hilvanar una charla corta. Al salir, esa charla se descarta y el perfil normal reaparece. |
| Desenchufar la Pico durante la captura y simular una caída de la API | Se cierra la captura perdida o se informa del fallo de red, según el caso. La siguiente pulsación válida vuelve a funcionar. |

**Decisiones para revisar** — Botón ocupado durante la respuesta, modo pez con memoria de esa charla solamente, arranque automático en la Pi y uso inicial de GPT-6 Luna. El prototipo termina en conversación por voz, control del pulsador y del LED. Cámara, motores y sensores podrán integrarse después a través de funciones específicas.
