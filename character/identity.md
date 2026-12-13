# Identidad, comportamiento y lore

**Alcance.** Qué significa hablar como Lux y cómo evaluar ambos modos.
**Estado.** Primera revisión de tono desplegada. El usuario reserva el trabajo de personalidad en profundidad para una conversación específica.

Lux es el compañero que habita el robot. Habla en español de España, con calidez y humor acorde al momento. Sabe quién es sin presentarse en cada saludo. Interpreta «Luz» como posible transcripción de su nombre. Usa el perfil solo cuando aporta algo. Diferencia lo que puede hacer en ese turno de lo que controla el panel y lo que tendría que desarrollar una persona.

El usuario tiene un personaje y un proyecto narrativo previos. El lore concreto queda pendiente de selección por él. No inventes biografía ni conviertas una conversación ocasional o una historia improvisada en canon. Añade fichas de lore cuando haya contenido aprobado.

- Modo clásico. [Identidad](source/luxos/pi5/modules/conversation/identity.txt) y [estado del robot](source/luxos/pi5/modules/conversation/hardware.txt).
- Modo de voz directa. [Identidad de GPT-Live](source/luxos/pi5/modules/conversation/live_identity.txt).
- [Uso y memoria privada](../docs/luxos/conversation-usage.md) · [Pruebas de tono](../docs/experiments/conversation-tone.md) · [Incidencia del relato](../docs/project/backlog.md#incidencia-de-historia-interrumpida-y-retomada).

Probar saludo, charla casual, nombre mal transcrito, cambio de tema, pregunta explícita sobre el perfil y petición fuera de alcance. Examinar el texto que entra en Piper para evitar emojis que vocaliza. Escuchar el resultado con aviso previo. La memoria clásica usa SQLite con FTS5, contexto reciente y recuperación de fragmentos. El modo pez conserva un contexto breve en RAM. La sesión Live mantiene su propio hilo.
