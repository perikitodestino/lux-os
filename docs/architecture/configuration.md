# Configuración de la Pi

**Alcance.** Fuente de cada ajuste de Lux en `~/Lux/config`.
**Estado.** Política aprobada el 18 de diciembre de 2026.

- `config.toml` identifica módulos, parámetros de proceso y dispositivos. Solo `[movement].port` identifica el USB verificado del robot. La activación de sensores pertenece al módulo. Los parámetros de procesamiento de conversación y volúmenes base son estructurales.
- `conversation/stt` conserva el reconocimiento clásico elegido en Conversación. Valores base (original por defecto), q8, hitz8, fast y surus. Se fija al iniciar cada captura, tanto manual como por invocación. GPT Live usa su propio audio.
- `conversation/pause_ms` fija el silencio final de una intervención por voz. Admite 1000 (predeterminado), 2000, 3000, 4000 o 5000 ms.
- `conversation/follow` guarda la espera por silencio en segundos (5, 10, 15, 20, 30, 45 o 60). Cero o ausencia selecciona una respuesta.
- `conversation/wake` guarda off, test (solo contador local) u on. Valor inicial off. Solo se aplica con conversación clásica encendida.
- `conversation/{enabled,mode,voice,notice,model}` conserva las elecciones de usuario. Activación on/off, modo classic/live, voz clásica del catálogo, avisos locales (auto o Kitten Pico) y modelo de texto opcional. Ausencia de preferencia inicial implica conversación apagada. Un valor inválido se investiga. El despliegue no escribe preferencias.
- `sensors/claps.json` guarda la automatización y umbral del sensor. `movement/` queda para ajustes persistentes del lector. El límite de tracción gestionado por el firmware permanece en la Pico 2 W.
- `secrets/{openai.key,govee.json,pico-link.json}` solo para el usuario local. En Windows se conserva la ubicación privada de emparejamiento existente. Ningún secreto viaja en el paquete de software.
- Perfil y memoria residen en [character](../../character/README.md). La identidad programada se versiona con el código. Los bloqueos y mensajes entre procesos son efímeros.

Un ajuste nuevo pertenece a un único lugar. Si cambia de ubicación, migra el valor efectivo, valida su lectura desde la web y el servicio y retira el origen de la configuración nueva.
