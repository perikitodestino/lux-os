# Pulsador y LED de grabación

**Alcance.** Pulsador en GP14 y LED verde en GP15, con la Pico conectada por USB.

**Estado.** Histórico. La voz se controla desde el panel. GP14 y GP15 ya no se inicializan en el firmware RC.

## Registro

Se hicieron pruebas de pulsación y LED con la Pico conectada al PC y después a la Pi. Se consolidó el montaje de **GP14** con pulsador a GND y **GP15** con LED verde y resistencia de **220 Ω**. Se pasó de reflejar directamente el botón a encender el LED cuando la Pi confirma la grabación. El resultado se incorporó al [firmware del botón](../../archive/prototypes/conversation/pico_main.py) y al [modo de conversación](../luxos/conversation-usage.md).


El ajuste 052d40b deshabilitó el botón. El firmware posterior 155cfb4 eliminó la configuración de ambos pines. Se observó brillo variable en el indicador GP14 de la placa auxiliar al acercar la mano sin el pulsador. Esa observación por sí sola no prueba actividad programada ni avería.
