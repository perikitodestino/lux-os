# Pulsador y LED de grabación

**Alcance.** Pulsador en GP14 y LED verde en GP15, con la Pico conectada por USB.

**Estado.** Histórico. La voz se controla desde el panel. GP14 y GP15 ya no se inicializan en el firmware RC.

## Registro

Se hicieron pruebas de pulsación y LED con la Pico conectada al PC y después a la Pi. Se consolidó el montaje de **GP14** con pulsador a GND y **GP15** con LED verde y resistencia de **220 Ω**. Se pasó de reflejar directamente el botón a encender el LED cuando la Pi confirma la grabación. El resultado se incorporó al [firmware del botón](../../archive/prototypes/conversation/pico_main.py) y al [modo de conversación](../luxos/conversation-usage.md).

El ajuste `052d40b` deshabilitó el botón. El firmware posterior `155cfb4` eliminó la configuración de ambos pines.

## GP14 sin pulsador

El 10/12/2026, con la **Pico WH (RP2040)**, variaba el brillo del indicador de la placa auxiliar al acercar la mano. Se configuró GP14 como entrada y se contaron los niveles altos de 25 lecturas por ajuste.

| Ajuste | Lecturas en alto |
| --- | ---: |
| Sin resistencia interna | 18/25 |
| `Pin.PULL_DOWN` | 0/25 |
| `Pin.PULL_UP` | 25/25 |

Se devolvió el pin a `Pin.IN` con `pull=None` y se restableció el programa de tracción. El resultado es compatible con una entrada flotante que responde a las resistencias internas. El brillo solo no acredita una salida PWM, una avería ni una corrección persistente. No trasladar esta medida a la Pico 2 W. Antes de repetir una prueba rige la [identificación de banco](../../experiments/pico-wh/README.md).
