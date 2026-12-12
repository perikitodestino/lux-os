# Conversación y activación por nombre

**Alcance.** Conversación por pulsación mantenida y ensayo de activación al oír «Lux».

**Estado.** Ensayo de activación retirado. Se restauró la conversación con el botón físico.

## Registro

- El prototipo de pulsador, ALSA, Whisper, respuesta de texto, memoria conversacional y Piper llegó a una prueba de voz completa. Su código se integró en [modules/conversation](../../luxos/pi5/modules/conversation/). El [plan original](../../archive/documents/conversation-prototype-plan.md) queda como referencia histórica.
- Se probó activar diciendo «Lux», la prueba falló y el usuario pidió restaurar la conversación con el botón físico. El ensayo queda retirado. Cualquier reanudación debe comprobar detección del nombre, falsas activaciones y convivencia con reproducción. Los asuntos de personalidad y la historia cortada se mantienen en el [trabajo pendiente](../project/backlog.md).
