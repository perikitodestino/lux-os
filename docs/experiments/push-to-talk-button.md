# Pulsador y LED de grabación

**Alcance.** Pulsador en GP14 y LED verde en GP15, con la Pico conectada por USB.

**Estado.** El resultado se integró en el firmware del pulsador.

## Registro

Se hicieron pruebas de pulsación y LED con la Pico conectada al PC y después a la Pi. Se consolidó el montaje de **GP14** con pulsador a GND y **GP15** con LED verde y resistencia de **220 Ω**. Se pasó de reflejar directamente el botón a encender el LED cuando la Pi confirma la grabación. El resultado se incorporó al [firmware del botón](../../pico/main.py) y al [modo de conversación](../conversation-usage.md).
