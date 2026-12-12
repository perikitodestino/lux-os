# 004 · Rearme y cambios de sentido

**Alcance.** Pérdida de BLE y protección lógica de cada consigna.
**Estado.** Implementado el 8 de diciembre de 2026. Pendiente de validación física.

Al perder el enlace, parar. Reconectar con el stick desplazado no permite arrancar. Se exige centrar antes de volver a moverlo. La inversión se gestiona por rueda incluso si el stick atraviesa deprisa el centro. El mando puede enviar únicamente cambios, por lo que el tiempo desde el último informe no equivale por sí solo a desconexión. [Protocolo](../../luxos/protocols/drive.md).
