# Tono y saludo de Lux

**Alcance.** Pruebas de texto de Luna en la Pi con bases temporales y síntesis del saludo con Piper.

**Estado.** Primer ajuste desplegado. Queda valorar una conversación normal con el botón y el historial real.

## Registro

El 6 de diciembre de 2026 se ejecutó [Dialogue](../../luxos/pi5/modules/conversation/dialogue.py) en la Pi con Luna y bases temporales. La primera versión omitió los emojis y seguía usando el nombre de su interlocutor como muletilla. Una revisión de [identity.txt](../../luxos/pi5/modules/conversation/identity.txt) aclaró cuándo usar el perfil personal y cómo responder a «Luz» incluso si el historial contiene saludos que corrigen el nombre. Las seis pruebas de [regresión](../../tests/) pasaron en la Pi.

Con el ajuste, las dos variantes del saludo devolvieron «Sí, aquí estoy». También se comprobaron charla casual, una orden de movimiento que Lux aún no puede ejecutar, un cambio de tema después de una historia simulada y una pregunta explícita sobre el perfil. Las seis respuestas llegaron sin emojis. Piper sintetizó el saludo y la reproducción lanzada desde la Pi se oyó en el altavoz. Se verificó el arranque del servicio y la conexión con la Pico tras el despliegue. Queda por probar el turno con el panel, el micrófono y el historial de uso normal.
